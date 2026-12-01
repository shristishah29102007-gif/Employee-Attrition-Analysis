"""
forms.py — The employee profile form shared by Risk Assessment and the Simulator.

Key ideas for beginners:
- st.session_state is a dictionary that survives page changes and reruns.
  We keep the current employee profile in st.session_state["profile"].
- st.form groups widgets so the app only reruns when "Submit" is pressed,
  not after every single change.
- Each widget key includes a version number. When a sample employee is
  loaded, the version goes up, so all widgets restart with the new values.
"""

import streamlit as st

from src.config import (
    MODEL_FEATURES, CATEGORICAL_FEATURES, RATING_LABELS, FEATURE_LABELS,
)
from src.data_loader import get_default_profile, profile_from_employee

# How the 30 inputs are grouped into tabs (6 + 7 + 6 + 4 + 7 = 30)
FIELD_GROUPS = {
    "Role & work": ["Department", "JobRole", "JobLevel", "OverTime", "BusinessTravel",
                    "JobInvolvement", "PerformanceRating"],
    "Satisfaction": ["JobSatisfaction", "EnvironmentSatisfaction",
                     "RelationshipSatisfaction", "WorkLifeBalance"],
    "Tenure & career": ["YearsAtCompany", "TotalWorkingYears", "YearsInCurrentRole",
                        "YearsWithCurrManager", "YearsSinceLastPromotion",
                        "NumCompaniesWorked", "TrainingTimesLastYear"],
    "Compensation": ["MonthlyIncome", "PercentSalaryHike", "StockOptionLevel",
                     "DailyRate", "HourlyRate", "MonthlyRate"],
    "Personal": ["Age", "Gender", "MaritalStatus", "Education", "EducationField",
                 "DistanceFromHome"],
}
assert sorted(sum(FIELD_GROUPS.values(), [])) == sorted(MODEL_FEATURES)

# Small whole-number scales shown as dropdowns instead of number boxes
DROPDOWN_NUMERIC = {"JobLevel", "StockOptionLevel"} | set(RATING_LABELS)

HELP_TEXT = {
    "DailyRate": "Field from the dataset; its exact meaning is not documented. Default is the median.",
    "HourlyRate": "Field from the dataset; its exact meaning is not documented. Default is the median.",
    "MonthlyRate": "Field from the dataset; its exact meaning is not documented. Default is the median.",
    "MonthlyIncome": "Monthly income as recorded in the dataset (currency not specified).",
    "JobLevel": "1 = entry level … 5 = most senior.",
    "StockOptionLevel": "0 = none … 3 = highest.",
    "TotalWorkingYears": "Must be at least Years at company.",
}


def ensure_profile_state(df) -> None:
    """Create the shared session values the first time the app runs."""
    if "profile" not in st.session_state:
        st.session_state["profile"] = get_default_profile(df)
    if "form_version" not in st.session_state:
        st.session_state["form_version"] = 0


def sample_loader(df) -> None:
    """Let the user prefill the form with a typical profile or a dataset employee."""
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        employee = st.selectbox(
            "Prefill from a sample employee (optional)",
            options=sorted(df["EmployeeNumber"].tolist()),
            index=None,
            placeholder="Choose an EmployeeNumber from the dataset",
            help="Fills all 30 fields with one employee's values from the sample dataset.",
        )
    with c2:
        st.write("")
        st.write("")
        if st.button("Load employee", width="stretch", disabled=employee is None):
            st.session_state["profile"] = profile_from_employee(df, int(employee))
            st.session_state["form_version"] += 1
            st.session_state.pop("assessment", None)
            st.rerun()
    with c3:
        st.write("")
        st.write("")
        if st.button("Reset to typical", width="stretch"):
            st.session_state["profile"] = get_default_profile(df)
            st.session_state["form_version"] += 1
            st.session_state.pop("assessment", None)
            st.rerun()


def _widget(col: str, value, categories: dict, ranges: dict, key: str):
    label = FEATURE_LABELS.get(col, col)
    help_text = HELP_TEXT.get(col)

    if col in CATEGORICAL_FEATURES:
        options = categories[col]
        index = options.index(value) if value in options else 0
        return st.selectbox(label, options, index=index, key=key, help=help_text,
                            format_func=lambda v: v.replace("_", " "))

    r = ranges[col]
    if col in DROPDOWN_NUMERIC:
        options = list(range(r["min"], r["max"] + 1))
        labels = RATING_LABELS.get(col, {})
        index = options.index(value) if value in options else 0
        return st.selectbox(label, options, index=index, key=key, help=help_text,
                            format_func=lambda v: f"{v} · {labels[v]}" if v in labels else str(v))

    value = min(max(int(value), r["min"]), r["max"])
    step = 100 if col in ("MonthlyIncome", "MonthlyRate") else 1
    return int(st.number_input(label, min_value=r["min"], max_value=r["max"], value=value,
                               step=step, key=key, help=help_text))


def profile_form(prefix: str, categories: dict, ranges: dict, submit_label: str):
    """Draw the 30-field form. Returns the new profile dict when submitted, else None."""
    profile = st.session_state["profile"]
    version = st.session_state["form_version"]
    new_profile = {}

    with st.form(f"{prefix}_form", border=True):
        st.caption("All 30 fields start with typical values. Review each tab, change what "
                   "you know, then submit.")
        tabs = st.tabs(list(FIELD_GROUPS))
        for tab, (group, fields) in zip(tabs, FIELD_GROUPS.items()):
            with tab:
                cols = st.columns(3)
                for i, col in enumerate(fields):
                    with cols[i % 3]:
                        new_profile[col] = _widget(col, profile[col], categories, ranges,
                                                   key=f"{prefix}_{col}_{version}")
        submitted = st.form_submit_button(submit_label, type="primary", width="stretch")

    if submitted:
        return {col: new_profile[col] for col in MODEL_FEATURES}
    return None
