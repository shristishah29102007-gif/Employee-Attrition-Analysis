"""
data_loader.py — Loads the dataset and the saved model, once, and makes predictions.

Why caching matters:
Streamlit re-runs the whole script every time the user clicks something.
Without caching, the CSV and the model would be re-read on every click.
@st.cache_data / @st.cache_resource keep them in memory after the first load.
"""

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from src.config import (
    DATA_PATH, MODEL_PATH, MODEL_FEATURES, CATEGORICAL_FEATURES,
    NUMERICAL_FEATURES, DECISION_THRESHOLD, TARGET,
)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
def add_helper_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Add grouping columns used ONLY by charts and filters (never by the model)."""
    df = df.copy()

    # 1 = left, 0 = stayed. The mean of this column is the attrition rate.
    df["AttritionFlag"] = (df[TARGET] == "Yes").astype(int)

    # Same tenure groups as the EDA notebook: 0–2, 3–5, 6–10, above 10
    df["TenureGroup"] = pd.cut(
        df["YearsAtCompany"],
        bins=[-1, 2, 5, 10, np.inf],
        labels=["0–2 years", "3–5 years", "6–10 years", "Above 10 years"],
    )

    df["AgeGroup"] = pd.cut(
        df["Age"],
        bins=[0, 25, 35, 45, 55, 200],
        labels=["18–25", "26–35", "36–45", "46–55", "56+"],
    )

    df["PromotionGroup"] = pd.cut(
        df["YearsSinceLastPromotion"],
        bins=[-1, 0, 2, 5, np.inf],
        labels=["Promoted this year", "1–2 years", "3–5 years", "6+ years"],
    )

    # Income quartiles: four groups with roughly equal numbers of employees.
    # Labels show the actual monthly income range of each group.
    edges = np.array(df["MonthlyIncome"].quantile([0, 0.25, 0.5, 0.75, 1.0]), dtype=float)
    edges[0] -= 1  # make sure the lowest value falls inside the first bin
    labels = []
    for i in range(4):
        low = int(edges[i]) + 1
        high = int(edges[i + 1])
        labels.append(f"Q{i + 1}: {low:,}–{high:,}")
    df["IncomeBand"] = pd.cut(df["MonthlyIncome"], bins=edges, labels=labels)

    return df


@st.cache_data(show_spinner="Loading workforce data...")
def load_data() -> pd.DataFrame:
    """Load the cleaned CSV and add the helper columns."""
    df = pd.read_csv(DATA_PATH)
    return add_helper_columns(df)


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner="Loading attrition model...")
def load_model():
    """Load the saved scikit-learn Pipeline (preprocessing + LogisticRegression)."""
    return joblib.load(MODEL_PATH)


def get_model_categories(model) -> dict:
    """Read the allowed category values straight from the trained encoder.

    Why: the encoder uses handle_unknown='ignore' with drop='first'. A typo
    such as 'Research and Development' instead of 'Research & Development'
    would NOT raise an error. It would be silently treated like the dropped
    first category and give a wrong prediction. Building dropdowns from the
    model's own list makes that impossible.
    """
    encoder = model.named_steps["preprocessing"].named_transformers_["cat"]
    cat_columns = list(model.named_steps["preprocessing"].transformers_[1][2])
    return {col: list(cats) for col, cats in zip(cat_columns, encoder.categories_)}


def get_numeric_ranges(df: pd.DataFrame) -> dict:
    """Min, max and median for each numeric input, taken from the dataset."""
    return {
        col: {
            "min": int(df[col].min()),
            "max": int(df[col].max()),
            "median": int(df[col].median()),
        }
        for col in NUMERICAL_FEATURES
    }


def get_default_profile(df: pd.DataFrame) -> dict:
    """A 'typical' employee: median for numbers, most common value for categories."""
    profile = {}
    for col in MODEL_FEATURES:
        if col in CATEGORICAL_FEATURES:
            profile[col] = str(df[col].mode().iloc[0])
        else:
            profile[col] = int(df[col].median())
    return profile


def profile_from_employee(df: pd.DataFrame, employee_number: int) -> dict:
    """Copy the 30 model inputs of one employee in the dataset."""
    row = df.loc[df["EmployeeNumber"] == employee_number, MODEL_FEATURES].iloc[0]
    return {
        col: (str(row[col]) if col in CATEGORICAL_FEATURES else int(row[col]))
        for col in MODEL_FEATURES
    }


# ---------------------------------------------------------------------------
# Validation and prediction
# ---------------------------------------------------------------------------
def validate_profile(profile: dict, categories: dict, ranges: dict) -> list:
    """Return a list of readable problems. An empty list means the profile is valid."""
    problems = []

    missing = [f for f in MODEL_FEATURES if f not in profile]
    if missing:
        problems.append("Missing inputs: " + ", ".join(missing))
        return problems

    for col in CATEGORICAL_FEATURES:
        if profile[col] not in categories[col]:
            problems.append(f"{col}: '{profile[col]}' is not a recognised value.")

    for col in NUMERICAL_FEATURES:
        value, r = profile[col], ranges[col]
        if not r["min"] <= value <= r["max"]:
            problems.append(
                f"{col}: {value:,} is outside the dataset range ({r['min']:,}–{r['max']:,})."
            )

    # Logical tenure checks (same ideas as the cleaning notebook)
    if profile["YearsAtCompany"] > profile["TotalWorkingYears"]:
        problems.append("Years at company cannot be more than total working years.")
    for col, label in (
        ("YearsInCurrentRole", "Years in current role"),
        ("YearsWithCurrManager", "Years with current manager"),
        ("YearsSinceLastPromotion", "Years since last promotion"),
    ):
        if profile[col] > profile["YearsAtCompany"]:
            problems.append(f"{label} cannot be more than years at company.")

    return problems


def predict_probability(model, profile: dict) -> float:
    """Probability of Attrition = Yes for one profile.

    The DataFrame uses the 30 original feature names. The Pipeline does the
    scaling and encoding itself, so nothing is preprocessed here.
    """
    X = pd.DataFrame([profile], columns=MODEL_FEATURES)
    class_index = list(model.classes_).index(1)  # classes_ is [0, 1]
    return float(model.predict_proba(X)[0, class_index])


def predict_attrition(model, profile: dict) -> dict:
    """Probability plus the threshold decision (0.4)."""
    probability = predict_probability(model, profile)
    return {
        "probability": probability,
        "flagged": probability >= DECISION_THRESHOLD,
        "threshold": DECISION_THRESHOLD,
    }


@st.cache_resource(show_spinner=False)
def get_reference_point(_model, df: pd.DataFrame):
    """Average of the transformed dataset — the 'average employee' in model space.

    Used to explain which inputs pushed one estimate up or down. The leading
    underscore in _model tells Streamlit not to try to hash the model.
    """
    transformed = _model.named_steps["preprocessing"].transform(df[MODEL_FEATURES])
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()
    return np.asarray(transformed).mean(axis=0)
