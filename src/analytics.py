"""
analytics.py — Calculations used by the dashboards.

Every attrition rate in the app comes from rate_by(), so the denominator is
always the same:

    attrition rate of a group = employees who left in the group
                                / all employees in the group × 100
"""

import numpy as np
import pandas as pd

from src.config import MODEL_FEATURES, CATEGORICAL_FEATURES


def attrition_summary(df: pd.DataFrame) -> dict:
    """Headline numbers for any (filtered or full) DataFrame."""
    total = len(df)
    left = int(df["AttritionFlag"].sum()) if total else 0
    return {
        "total": total,
        "left": left,
        "stayed": total - left,
        "rate": (left / total * 100) if total else 0.0,
    }


def rate_by(df: pd.DataFrame, column: str, label_map: dict = None) -> pd.DataFrame:
    """Attrition rate for each value of `column`.

    Returns one row per group with: Group, Employees, Left, Stayed, Rate (%).
    Groups with zero employees are dropped.
    """
    grouped = (
        df.groupby(column, observed=True)["AttritionFlag"]
        .agg(Employees="count", Left="sum")
        .reset_index()
    )
    grouped = grouped[grouped["Employees"] > 0]
    grouped["Stayed"] = grouped["Employees"] - grouped["Left"]
    grouped["Rate"] = grouped["Left"] / grouped["Employees"] * 100
    grouped = grouped.rename(columns={column: "Group"})

    if label_map:
        grouped["Group"] = grouped["Group"].map(
            lambda v: f"{v} · {label_map[v]}" if v in label_map else str(v)
        )
    else:
        grouped["Group"] = grouped["Group"].astype(str)
    return grouped.reset_index(drop=True)


def group_rate(df: pd.DataFrame, mask: pd.Series) -> dict:
    """Attrition rate inside a group and among everyone else."""
    inside, outside = df[mask], df[~mask]
    return {
        "in_n": len(inside),
        "in_rate": inside["AttritionFlag"].mean() * 100 if len(inside) else float("nan"),
        "out_n": len(outside),
        "out_rate": outside["AttritionFlag"].mean() * 100 if len(outside) else float("nan"),
    }


def feature_contributions(model, profile: dict, reference_point) -> pd.DataFrame:
    """How much each input moved this estimate compared with the average employee.

    For Logistic Regression this is exact arithmetic, not a guess:
        contribution = coefficient × (employee's transformed value − average transformed value)
    Contributions are in log-odds units. Positive pushes the estimate up,
    negative pushes it down. One-hot columns are added back together so each
    of the 30 original inputs appears once.

    This describes the model's arithmetic. It does NOT tell us why a real
    person might leave.
    """
    preprocessing = model.named_steps["preprocessing"]
    classifier = model.named_steps["classification"]

    X = pd.DataFrame([profile], columns=MODEL_FEATURES)
    transformed = preprocessing.transform(X)
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()
    transformed = np.asarray(transformed)[0]

    contributions = classifier.coef_[0] * (transformed - reference_point)
    names = preprocessing.get_feature_names_out()

    def original_feature(encoded_name: str) -> str:
        name = encoded_name.split("__", 1)[-1]  # remove 'num__' / 'cat__'
        for col in CATEGORICAL_FEATURES:
            if name.startswith(col + "_"):
                return col
        return name

    result = (
        pd.DataFrame({"Feature": [original_feature(n) for n in names],
                      "Contribution": contributions})
        .groupby("Feature", as_index=False)["Contribution"].sum()
    )
    result["Abs"] = result["Contribution"].abs()
    return result.sort_values("Abs", ascending=False).drop(columns="Abs").reset_index(drop=True)


def risk_band(probability: float, bands: list) -> dict:
    """Return the display band (label, colour key) that a probability falls into."""
    for band in bands:
        if band["min"] <= probability < band["max"]:
            return band
    return bands[-1]


def format_p_value(p: float) -> str:
    """8.1584e-21 -> '8.16 × 10⁻²¹' ; 0.0005563 -> '0.0005563'."""
    if p >= 0.0001:
        return f"{p:.4g}"
    mantissa, exponent = f"{p:.2e}".split("e")
    superscripts = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    return f"{mantissa} × 10{str(int(exponent)).translate(superscripts)}"
