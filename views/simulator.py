"""Page 5 — Retention Simulator: compare model estimates for hypothetical changes."""

import streamlit as st

from src.charts import scenario_bar
from src.config import DECISION_THRESHOLD, FEATURE_LABELS, RATING_LABELS, CATEGORICAL_FEATURES
from src.data_loader import (
    get_model_categories, get_numeric_ranges, validate_profile, predict_probability,
)
from src.forms import ensure_profile_state, sample_loader, profile_form, _widget
from src.recommendations import SIMULATOR_ACTIONS
from src.resources import get_data, get_model
from src.styles import page_header, section, kpi_card

df = get_data()
model = get_model()
categories = get_model_categories(model)
ranges = get_numeric_ranges(df)
ensure_profile_state(df)

page_header(
    "Retention Simulator",
    "Start from an employee profile, change a few inputs, and compare the model's estimates. "
    "This explores the model's behaviour. It does not show what a real HR action would achieve.",
)

st.info(
    "**Hypothetical only.** A lower estimate after a change means the model scores that profile "
    "lower. It does not prove that making the change in real life would prevent attrition.",
    icon=":material/science:",
)

# ---------------------------------------------------------------- Baseline
section("1. Baseline profile",
        "Uses the profile from Risk Assessment. You can also load a sample employee or edit it here.")
with st.expander("View or edit the baseline profile", icon=":material/person:"):
    sample_loader(df)
    edited = profile_form("sim_base", categories, ranges, "Update baseline profile")
    if edited is not None:
        problems = validate_profile(edited, categories, ranges)
        if problems:
            st.error("**Please fix these inputs:**\n\n" + "\n".join(f"- {p}" for p in problems))
        else:
            st.session_state["profile"] = edited
            st.session_state.pop("assessment", None)
            st.session_state["form_version"] += 1
            st.rerun()

base = st.session_state["profile"]
base_problems = validate_profile(base, categories, ranges)
if base_problems:
    st.error("The baseline profile has invalid values. Edit it above.")
    st.stop()

# ---------------------------------------------------------------- Changes
ADJUSTABLE = list(SIMULATOR_ACTIONS)

section("2. Hypothetical changes",
        "Pick the inputs an HR action might influence, then set their hypothetical values.")
chosen = st.multiselect(
    "Inputs to change",
    ADJUSTABLE,
    default=["OverTime", "JobSatisfaction"],
    format_func=lambda c: FEATURE_LABELS[c],
)

scenario = dict(base)
version = st.session_state["form_version"]
if chosen:
    cols = st.columns(min(len(chosen), 3))
    for i, col in enumerate(chosen):
        with cols[i % len(cols)]:
            current = base[col]
            shown = (f"{current} · {RATING_LABELS[col][current]}" if col in RATING_LABELS
                     else str(current).replace("_", " ") if col in CATEGORICAL_FEATURES
                     else f"{current:,}")
            st.caption(f"Current: **{shown}**")
            scenario[col] = _widget(col, current, categories, ranges, key=f"sim_{col}_{version}")
else:
    st.caption("Choose at least one input above.")

problems = validate_profile(scenario, categories, ranges)
if problems:
    st.error("**This scenario is not valid:**\n\n" + "\n".join(f"- {p}" for p in problems))
    st.stop()

# ---------------------------------------------------------------- Results
original_p = predict_probability(model, base)
scenario_p = predict_probability(model, scenario)
delta_pts = (scenario_p - original_p) * 100

section("3. Comparison")
k = st.columns(3)
with k[0]:
    kpi_card("Original estimate", f"{original_p * 100:.1f}%",
             "Flagged" if original_p >= DECISION_THRESHOLD else "Not flagged",
             "red" if original_p >= DECISION_THRESHOLD else "teal")
with k[1]:
    kpi_card("Hypothetical estimate", f"{scenario_p * 100:.1f}%",
             "Flagged" if scenario_p >= DECISION_THRESHOLD else "Not flagged",
             "red" if scenario_p >= DECISION_THRESHOLD else "teal")
with k[2]:
    kpi_card("Difference", f"{delta_pts:+.1f} pts", "Percentage points (hypothetical − original)",
             "green" if delta_pts < 0 else ("red" if delta_pts > 0 else "navy"))

a, b = st.columns([1.2, 1])
with a:
    st.plotly_chart(scenario_bar(original_p, scenario_p, DECISION_THRESHOLD))
with b:
    changed = [c for c in chosen if scenario[c] != base[c]]
    if not changed:
        st.markdown("No values have been changed yet, so both estimates are the same.")
    else:
        crossed = (original_p >= DECISION_THRESHOLD) != (scenario_p >= DECISION_THRESHOLD)
        direction = "lower" if delta_pts < 0 else "higher"
        st.markdown(
            f"With {len(changed)} change(s), the model's estimate is **{abs(delta_pts):.1f} "
            f"percentage points {direction}**."
        )
        if crossed:
            st.markdown(
                f"The scenario **crosses the {DECISION_THRESHOLD * 100:.0f}% flag threshold** "
                f"({'from flagged to not flagged' if delta_pts < 0 else 'from not flagged to flagged'})."
            )
        if "MonthlyIncome" in changed:
            st.caption("Note: monthly income is very closely tied to job level (r = 0.95). Changing "
                       "income alone creates a combination that is rare in the data, so treat this "
                       "estimate with extra caution.")
        if "YearsSinceLastPromotion" in changed:
            st.caption("Note: a promotion in real life would usually change job level and income too. "
                       "Only the value you changed is altered here.")

if chosen:
    section("Changed inputs and possible HR actions")
    rows = []
    for c in chosen:
        if scenario[c] == base[c]:
            continue
        rows.append({
            "Input": FEATURE_LABELS[c],
            "Original": str(base[c]).replace("_", " "),
            "Hypothetical": str(scenario[c]).replace("_", " "),
            "Possible HR action to explore": SIMULATOR_ACTIONS[c],
        })
    if rows:
        st.dataframe(rows, hide_index=True)
    else:
        st.caption("Change a value above to see related HR actions.")

st.caption(
    "Each estimate comes from the same saved Logistic Regression model. Changes are applied one "
    "scenario at a time with all other inputs held fixed, which real life rarely allows. "
    "The model itself detects only about 43% of actual leavers."
)
