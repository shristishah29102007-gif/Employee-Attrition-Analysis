"""Page 4 — Risk Assessment + Retention Recommendations for one employee profile."""

import streamlit as st

from src.analytics import attrition_summary, feature_contributions, risk_band
from src.charts import risk_gauge, contribution_bar
from src.config import (
    DECISION_THRESHOLD, RISK_BANDS, MODEL_METRICS, FEATURE_LABELS, RATING_LABELS,
    CATEGORICAL_FEATURES,
)
from src.data_loader import (
    get_model_categories, get_numeric_ranges, validate_profile, predict_attrition,
    get_reference_point,
)
from src.forms import ensure_profile_state, sample_loader, profile_form
from src.recommendations import build_recommendations
from src.resources import get_data, get_model
from src.styles import page_header, section, card, badge

df = get_data()
model = get_model()
categories = get_model_categories(model)
ranges = get_numeric_ranges(df)
base_rate = attrition_summary(df)["rate"]
ensure_profile_state(df)

page_header(
    "Employee Attrition Risk Assessment",
    "Enter an employee's details to get the model's estimated probability of attrition, "
    "with transparent retention suggestions. This is a decision-support estimate, not a prediction "
    "of what any individual will do.",
)

# ---------------------------------------------------------------- Input
section("1. Employee profile")
sample_loader(df)
submitted = profile_form("risk", categories, ranges, "Estimate attrition risk")

if submitted is not None:
    problems = validate_profile(submitted, categories, ranges)
    if problems:
        st.error("**Please fix these inputs before estimating:**\n\n" +
                 "\n".join(f"- {p}" for p in problems), icon=":material/error:")
        st.stop()
    st.session_state["profile"] = submitted
    st.session_state["assessment"] = predict_attrition(model, submitted)

assessment = st.session_state.get("assessment")
if assessment is None:
    st.info("Fill in the profile and press **Estimate attrition risk** to see the result.",
            icon=":material/arrow_upward:")
    st.stop()

profile = st.session_state["profile"]
p = assessment["probability"]
band = risk_band(p, RISK_BANDS)

# ---------------------------------------------------------------- Result
section("2. Estimated risk")
g, r = st.columns([1, 1.3])
with g:
    st.plotly_chart(risk_gauge(p, DECISION_THRESHOLD))
with r:
    st.markdown(badge(band["label"], band["color"]) + "&nbsp;&nbsp;" +
                badge("Flagged for HR attention" if assessment["flagged"] else "Not flagged",
                      "red" if assessment["flagged"] else "teal"),
                unsafe_allow_html=True)
    st.write("")
    if assessment["flagged"]:
        st.markdown(
            f"The model estimates a **{p * 100:.1f}%** probability of attrition for this profile. "
            f"That is **at or above the {DECISION_THRESHOLD * 100:.0f}% threshold**, so the profile "
            f"is flagged for a closer HR conversation."
        )
    else:
        st.markdown(
            f"The model estimates a **{p * 100:.1f}%** probability of attrition for this profile. "
            f"That is **below the {DECISION_THRESHOLD * 100:.0f}% threshold**, so it is not flagged. "
            f"This does **not** mean the employee will stay."
        )
    st.markdown(
        f"For comparison, **{base_rate:.1f}%** of all employees in the dataset left."
    )
    st.caption(
        f"Why {DECISION_THRESHOLD * 100:.0f}% and not 50%? A lower threshold catches more people who "
        "might leave, at the cost of more false alarms. It was chosen during model validation. "
        "The 20% line between lower and moderate is only a display band for readability."
    )

st.warning(
    f"**Model limitation:** on the test data this model correctly flagged only "
    f"{MODEL_METRICS['confusion_matrix']['tp']} of {MODEL_METRICS['support_yes']} employees who "
    f"actually left (recall ≈ {MODEL_METRICS['recall_yes'] * 100:.0f}%). It misses many leavers, "
    f"so a low estimate is not reassurance and a high estimate is not certainty.",
    icon=":material/warning:",
)

# ---------------------------------------------------------------- Details
section("3. Recommendations and explanation")
t1, t2, t3 = st.tabs(["Retention suggestions", "What moved this estimate", "Profile used"])

with t1:
    recs = build_recommendations(profile, df)
    st.caption(
        "Suggestions come from simple, visible rules applied to this profile, not from the model. "
        "Each shows the attrition rate observed in the dataset for employees who share the same "
        "condition. They are prompts to investigate, not proven solutions, and they do not reveal "
        "why this individual might leave."
    )
    if not recs:
        card("No rule-based flags",
             "<p>None of the transparent rules (overtime, low satisfaction, poor work-life balance, "
             "short tenure, long time since promotion, frequent travel, low involvement) apply to "
             "this profile. Regular check-ins remain good practice.</p>", "green")
    for rec in recs:
        tone = "red" if rec["in_rate"] > rec["out_rate"] else "amber"
        card(
            rec["factor"],
            f"""
<p><b>Triggered by:</b> {rec['trigger']}</p>
<p><b>Why HR might look into it:</b> in the dataset, {rec['in_rate']:.1f}% of
{rec['group_name']} left (n = {rec['in_n']:,}), compared with {rec['out_rate']:.1f}% of other
employees (n = {rec['out_n']:,}). This is an observed association, not proof of cause.</p>
<p><b>Possible action:</b> {rec['action']}</p>
<p><b>Suggested follow-up:</b> {rec['follow_up']}</p>
<p><b>Measure with:</b> {rec['metric']}</p>
""",
            tone,
        )

with t2:
    reference = get_reference_point(model, df)
    contrib = feature_contributions(model, profile, reference)
    a, b = st.columns([1.4, 1])
    with a:
        st.plotly_chart(contribution_bar(contrib))
    with b:
        st.markdown(
            "This chart shows how the model's arithmetic arrived at the estimate. Each bar "
            "compares this employee's value with the **average employee in the dataset**:"
        )
        st.markdown("- **Red** inputs pushed the estimate **up**.\n"
                    "- **Green** inputs pushed it **down**.")
        st.caption(
            "Values are in log-odds (the scale Logistic Regression works on). This explains the "
            "model, not the person: it does not identify the real reason anyone might leave. "
            "Closely related inputs (e.g. job level and income) can share or swap influence."
        )

with t3:
    rows = []
    for col, value in profile.items():
        if col in RATING_LABELS and value in RATING_LABELS[col]:
            shown = f"{value} · {RATING_LABELS[col][value]}"
        elif col in CATEGORICAL_FEATURES:
            shown = str(value).replace("_", " ")
        else:
            shown = f"{value:,}"
        rows.append({"Input": FEATURE_LABELS[col], "Value": shown})
    st.dataframe(rows, hide_index=True, height=420)
    st.page_link("views/simulator.py", label="Try hypothetical changes in the Retention Simulator",
                 icon=":material/tune:")
