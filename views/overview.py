"""Page 1 — Executive Overview: the workforce and attrition picture at a glance."""

import streamlit as st

from src.analytics import attrition_summary, rate_by
from src.charts import attrition_donut, count_bar, rate_bar
from src.config import STAT_TESTS
from src.resources import get_data
from src.styles import page_header, kpi_card, section, card

df = get_data()
s = attrition_summary(df)

page_header(
    "Executive Overview",
    "A quick view of the workforce and its attrition pattern. All figures are calculated "
    "from the IBM HR Analytics sample dataset (1,470 employees).",
)

# ---------------------------------------------------------------- KPI cards
overtime_n = int((df["OverTime"] == "Yes").sum())
avg_tenure = df["YearsAtCompany"].mean()
dept_rates = rate_by(df, "Department").sort_values("Rate", ascending=False)
top_dept = dept_rates.iloc[0]

row1 = st.columns(3)
with row1[0]:
    kpi_card("Total employees", f"{s['total']:,}", "Records in the sample dataset", "navy")
with row1[1]:
    kpi_card("Employees who stayed", f"{s['stayed']:,}",
             f"{s['stayed'] / s['total'] * 100:.1f}% of the workforce", "green")
with row1[2]:
    kpi_card("Employees who left", f"{s['left']:,}",
             f"{s['left'] / s['total'] * 100:.1f}% of the workforce", "red")

st.write("")
row2 = st.columns(3)
with row2[0]:
    kpi_card("Overall attrition rate", f"{s['rate']:.2f}%", "Left ÷ total employees", "amber")
with row2[1]:
    kpi_card("Employees working overtime", f"{overtime_n:,}",
             f"{overtime_n / s['total'] * 100:.1f}% of the workforce", "teal")
with row2[2]:
    kpi_card("Average tenure", f"{avg_tenure:.1f} years", "Mean years at the company", "teal")

# ---------------------------------------------------------------- Charts
section("Workforce composition",
        "How attrition is split overall, and how many employees each department has.")
c1, c2 = st.columns([1, 1.4])
with c1:
    st.plotly_chart(attrition_donut(s["stayed"], s["left"]))
with c2:
    st.plotly_chart(count_bar(rate_by(df, "Department"), "Employees by department"))

section("Where attrition is higher",
        "Rates use the right denominator: employees who left in a group ÷ all employees in that group. "
        "Red bars are above the overall rate.")
c3, c4 = st.columns(2)
with c3:
    st.plotly_chart(rate_bar(rate_by(df, "Department"), "Attrition rate by department",
                             reference_rate=s["rate"]))
with c4:
    st.plotly_chart(rate_bar(rate_by(df, "OverTime"), "Attrition rate by overtime",
                             reference_rate=s["rate"]))

# ---------------------------------------------------------------- Key findings
ot = rate_by(df, "OverTime").set_index("Group")
js = rate_by(df, "JobSatisfaction").set_index("Group")
roles = rate_by(df, "JobRole").sort_values("Rate", ascending=False)
top_role = roles.iloc[0]
tenure = STAT_TESTS["years_at_company"]

section("Key findings", "Observed patterns from the exploratory analysis.")
f1, f2 = st.columns(2)
with f1:
    card("Overtime",
         f"<p>Employees working overtime left at <b>{ot.loc['Yes', 'Rate']:.1f}%</b>, compared with "
         f"<b>{ot.loc['No', 'Rate']:.1f}%</b> for those who did not. A Chi-Square test found this "
         f"association statistically significant (p = 8.16 × 10⁻²¹).</p>", "red")
    card("Tenure",
         f"<p>Employees who left had spent on average <b>{tenure['mean_left']:.2f} years</b> at the "
         f"company, versus <b>{tenure['mean_stayed']:.2f} years</b> for those who stayed "
         f"(Welch's t-test, p = 2.29 × 10⁻⁷).</p>", "amber")
with f2:
    card("Job satisfaction",
         f"<p>Attrition was <b>{js.loc['1', 'Rate']:.1f}%</b> among employees with the lowest job "
         f"satisfaction (1) and <b>{js.loc['4', 'Rate']:.1f}%</b> among those with the highest (4). "
         f"The association is statistically significant (p = 0.000556).</p>", "amber")
    card("Department and role",
         f"<p><b>{top_dept['Group']}</b> has the highest department attrition rate "
         f"(<b>{top_dept['Rate']:.1f}%</b>). By job role, <b>{top_role['Group']}</b> is highest at "
         f"<b>{top_role['Rate']:.1f}%</b> ({int(top_role['Left'])} of {int(top_role['Employees'])} "
         f"employees).</p>", "accent")

st.info(
    "These are **associations** in a sample dataset. They show where attrition was higher, "
    "not that overtime, satisfaction or tenure *caused* employees to leave.",
    icon=":material/info:",
)
