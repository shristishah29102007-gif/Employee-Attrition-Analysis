"""Page 3 — Statistical Evidence: the actual hypothesis-test results from the EDA notebook."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analytics import rate_by, attrition_summary, format_p_value
from src.charts import rate_bar, _layout
from src.config import STAT_TESTS, RATING_LABELS, TOP_CORRELATIONS, COLORS as C
from src.resources import get_data
from src.styles import page_header, section, card, kpi_card

df = get_data()
overall_rate = attrition_summary(df)["rate"]

page_header(
    "Statistical Evidence",
    "The hypothesis tests run in the exploratory analysis, explained in plain language. "
    "All values come from the project notebook; nothing on this page is re-estimated.",
)

with st.expander("How to read these results", icon=":material/help:"):
    st.markdown(
        """
- **Null hypothesis (H₀)** — the "no relationship" starting assumption.
- **p-value** — if H₀ were true, how likely would a result at least this extreme be?
  A very small p-value (below the conventional 0.05 level) means the data are hard to
  explain by chance alone, so we reject H₀.
- **Statistically significant ≠ causal.** A test can show that two things move together
  in this dataset. It cannot show that one *causes* the other.
- **Statistically significant ≠ large.** Look at the actual rates and means to judge how
  big a difference is.
"""
    )


def result_row(statistic_label, statistic, p_value, dof=None):
    cols = st.columns(3)
    with cols[0]:
        kpi_card(statistic_label, f"{statistic:.4f}", "Test statistic", "navy")
    with cols[1]:
        kpi_card("p-value", format_p_value(p_value), "Below 0.05 → reject H₀", "teal")
    with cols[2]:
        if dof is not None:
            kpi_card("Degrees of freedom", str(dof), "For the Chi-Square distribution", "teal")
        else:
            kpi_card("Decision", "Reject H₀", "At the 0.05 level", "teal")


def does_and_doesnt(does, doesnt):
    a, b = st.columns(2)
    with a:
        card("What this result shows", f"<p>{does}</p>", "green")
    with b:
        card("What it does not show", f"<p>{doesnt}</p>", "amber")


tab1, tab2, tab3, tab4 = st.tabs(
    ["Overtime", "Job satisfaction", "Years at company", "Correlations"]
)

# ---------------------------------------------------------------- Overtime
with tab1:
    t = STAT_TESTS["overtime"]
    section("Is overtime associated with attrition?", t["test"])
    card("Hypotheses",
         "<p><b>H₀:</b> Overtime and attrition are independent (no association).<br>"
         "<b>H₁:</b> Overtime and attrition are associated.</p>")
    result_row("Chi-Square statistic", t["statistic"], t["p_value"], t["dof"])
    st.write("")
    a, b = st.columns([1.2, 1])
    with a:
        st.plotly_chart(rate_bar(rate_by(df, "OverTime"), "Observed attrition rate by overtime",
                                 reference_rate=overall_rate))
    with b:
        table = pd.crosstab(df["OverTime"], df["Attrition"], margins=True, margins_name="Total")
        st.markdown("**Observed counts (contingency table)**")
        st.dataframe(table)
        st.markdown(
            "**Interpretation:** the p-value is extremely small, so H₀ is rejected. In this "
            "dataset, attrition was about three times higher among employees working overtime."
        )
    does_and_doesnt(
        "Overtime status and leaving are statistically associated in this sample dataset.",
        "That overtime causes people to leave. Other factors linked to overtime (role, workload, "
        "department) may explain part of the pattern.",
    )

# ---------------------------------------------------------------- Job satisfaction
with tab2:
    t = STAT_TESTS["job_satisfaction"]
    section("Is job satisfaction associated with attrition?", t["test"])
    card("Hypotheses",
         "<p><b>H₀:</b> Job satisfaction level and attrition are independent.<br>"
         "<b>H₁:</b> Job satisfaction level and attrition are associated.</p>")
    result_row("Chi-Square statistic", t["statistic"], t["p_value"], t["dof"])
    st.write("")
    a, b = st.columns([1.2, 1])
    with a:
        st.plotly_chart(rate_bar(rate_by(df, "JobSatisfaction", RATING_LABELS["JobSatisfaction"]),
                                 "Observed attrition rate by job satisfaction",
                                 reference_rate=overall_rate))
    with b:
        table = pd.crosstab(df["JobSatisfaction"], df["Attrition"], margins=True, margins_name="Total")
        st.markdown("**Observed counts (contingency table)**")
        st.dataframe(table)
        st.markdown(
            "**Interpretation:** p = 0.000556 is below 0.05, so H₀ is rejected. Attrition was "
            "highest at satisfaction level 1 and lowest at level 4. Levels 2 and 3 were similar."
        )
    does_and_doesnt(
        "Job satisfaction level and attrition are statistically associated across the four levels.",
        "Which specific levels differ from each other (no pairwise tests were run), or that "
        "raising satisfaction would reduce attrition.",
    )

# ---------------------------------------------------------------- Tenure
with tab3:
    t = STAT_TESTS["years_at_company"]
    section("Does average tenure differ between leavers and stayers?", t["test"])
    card("Hypotheses",
         "<p><b>H₀:</b> Mean years at the company is the same for employees who stayed and "
         "employees who left.<br><b>H₁:</b> The means are different.</p>")
    result_row("t-statistic", t["statistic"], t["p_value"])
    st.write("")
    a, b = st.columns([1.2, 1])
    with a:
        fig = go.Figure()
        for label, colour in (("No", C["navy_light"]), ("Yes", C["red"])):
            fig.add_trace(go.Box(
                y=df.loc[df["Attrition"] == label, "YearsAtCompany"],
                name="Stayed" if label == "No" else "Left",
                marker_color=colour, boxmean=True,
                hovertemplate="%{y} years<extra></extra>",
            ))
        fig = _layout(fig, "Years at company: stayed vs left", height=380)
        fig.update_yaxes(title_text="Years at company")
        st.plotly_chart(fig)
        st.caption("Box = middle 50% of employees, line = median, dashed line = mean.")
    with b:
        c1, c2 = st.columns(2)
        with c1:
            kpi_card("Mean tenure — stayed", f"{t['mean_stayed']:.2f} yrs", "", "green")
        with c2:
            kpi_card("Mean tenure — left", f"{t['mean_left']:.2f} yrs", "", "red")
        st.write("")
        st.markdown(
            f"**Interpretation:** the difference of about "
            f"{t['mean_stayed'] - t['mean_left']:.1f} years is statistically significant "
            f"(p = {format_p_value(t['p_value'])}). Welch's version of the t-test was used "
            "because it does not assume both groups have equal variance."
        )
    does_and_doesnt(
        "On average, employees who left had shorter tenure than those who stayed.",
        "That short tenure causes leaving. Tenure is right-skewed (many short tenures, "
        "a few very long ones) and the two groups overlap a lot. Averages hide this spread.",
    )

# ---------------------------------------------------------------- Correlations
with tab4:
    section("Strongest correlations between numeric variables",
            "Pearson correlations from the EDA notebook (EmployeeNumber excluded).")
    corr = pd.DataFrame(TOP_CORRELATIONS, columns=["Variable 1", "Variable 2", "Correlation"])
    st.dataframe(
        corr, hide_index=True,
        column_config={"Correlation": st.column_config.ProgressColumn(
            "Correlation (r)", format="%.4f", min_value=0, max_value=1)},
    )
    card("Why this matters for the model",
         "<p>JobLevel and MonthlyIncome are almost interchangeable (r = 0.95), and the "
         "tenure-related variables move together. When inputs are this closely related, a "
         "Logistic Regression model can split their influence between them in unstable ways. "
         "That is one reason individual coefficients should not be read as the importance of "
         "a single factor.</p>", "amber")
