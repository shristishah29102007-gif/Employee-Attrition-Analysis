"""Page 2 — Workforce & Attrition Analytics: explore attrition with filters."""

import streamlit as st

from src.analytics import attrition_summary, rate_by
from src.charts import rate_bar, MIN_GROUP_SIZE
from src.config import RATING_LABELS
from src.resources import get_data
from src.styles import page_header, kpi_card, section

df = get_data()
overall = attrition_summary(df)

page_header(
    "Workforce & Attrition Analytics",
    "Filter the workforce and see how attrition rates differ between groups. Every rate is "
    "employees who left in a group ÷ all employees in that group.",
)

# ---------------------------------------------------------------- Filters
FILTERS = {
    "Department": "Department",
    "JobRole": "Job role",
    "Gender": "Gender",
    "AgeGroup": "Age group",
    "JobSatisfaction": "Job satisfaction",
    "OverTime": "Overtime",
    "BusinessTravel": "Business travel",
    "MaritalStatus": "Marital status",
    "TenureGroup": "Tenure group",
}


def options_for(col):
    if hasattr(df[col], "cat"):
        return list(df[col].cat.categories)
    return sorted(df[col].dropna().unique().tolist())


def reset_filters():
    for col in FILTERS:
        st.session_state[f"flt_{col}"] = []


with st.expander("Filters", expanded=True, icon=":material/filter_list:"):
    cols = st.columns(3)
    selections = {}
    for i, (col, label) in enumerate(FILTERS.items()):
        with cols[i % 3]:
            labels = RATING_LABELS.get(col, {})
            selections[col] = st.multiselect(
                label, options_for(col), key=f"flt_{col}",
                placeholder="All",
                format_func=lambda v, lb=labels: f"{v} · {lb[v]}" if v in lb else str(v).replace("_", " "),
            )
    st.button("Clear all filters", on_click=reset_filters, icon=":material/restart_alt:")

filtered = df
for col, chosen in selections.items():
    if chosen:
        filtered = filtered[filtered[col].isin(chosen)]

active = [FILTERS[c] for c, v in selections.items() if v]

# ---------------------------------------------------------------- Empty state
if filtered.empty:
    st.warning("No employees match these filters. Remove one or more filters to see results.",
               icon=":material/search_off:")
    st.stop()

# ---------------------------------------------------------------- KPIs
s = attrition_summary(filtered)
diff = s["rate"] - overall["rate"]
k = st.columns(4)
with k[0]:
    kpi_card("Employees in selection", f"{s['total']:,}",
             f"{s['total'] / overall['total'] * 100:.1f}% of workforce", "navy")
with k[1]:
    kpi_card("Left", f"{s['left']:,}", f"Stayed: {s['stayed']:,}", "red")
with k[2]:
    kpi_card("Attrition rate", f"{s['rate']:.1f}%", "In the current selection", "amber")
with k[3]:
    kpi_card("vs overall rate", f"{diff:+.1f} pts",
             f"Overall: {overall['rate']:.1f}%", "red" if diff > 0 else "green")

st.caption(("Active filters: " + ", ".join(active)) if active else "No filters applied — showing all employees.")
if s["total"] < MIN_GROUP_SIZE:
    st.warning(f"Only {s['total']} employees match. Rates based on small groups can change a lot "
               "with one or two people, so read them with caution.", icon=":material/warning:")

st.caption(f"Faded bars are groups with fewer than {MIN_GROUP_SIZE} employees. "
           "The dotted line is the attrition rate of the current selection. Hover for raw numbers.")


def chart(col, title, horizontal=False, sort=False, height=380):
    data = rate_by(filtered, col, RATING_LABELS.get(col))
    if data.empty:
        st.info(f"No data for {title.lower()}.")
        return
    st.plotly_chart(rate_bar(data, title, reference_rate=s["rate"], horizontal=horizontal,
                             sort=sort, height=height))


# ---------------------------------------------------------------- Tabs
t1, t2, t3, t4, t5, t6 = st.tabs(
    ["Organisation", "Work conditions", "Tenure & career", "Compensation", "Demographics",
     "Data table"]
)

with t1:
    a, b = st.columns(2)
    with a:
        chart("Department", "Attrition rate by department")
    with b:
        chart("BusinessTravel", "Attrition rate by business travel")
    chart("JobRole", "Attrition rate by job role", horizontal=True, sort=True, height=430)

with t2:
    a, b = st.columns(2)
    with a:
        chart("OverTime", "Attrition rate by overtime")
    with b:
        chart("JobSatisfaction", "Attrition rate by job satisfaction")
    a, b = st.columns(2)
    with a:
        chart("WorkLifeBalance", "Attrition rate by work-life balance")
    with b:
        chart("EnvironmentSatisfaction", "Attrition rate by environment satisfaction")

with t3:
    a, b = st.columns(2)
    with a:
        chart("TenureGroup", "Attrition rate by tenure group")
    with b:
        chart("PromotionGroup", "Attrition rate by years since last promotion")
    a, b = st.columns(2)
    with a:
        chart("JobLevel", "Attrition rate by job level")
    with b:
        chart("NumCompaniesWorked", "Attrition rate by number of previous companies")

with t4:
    a, b = st.columns(2)
    with a:
        chart("IncomeBand", "Attrition rate by monthly income quartile")
    with b:
        chart("StockOptionLevel", "Attrition rate by stock option level")
    st.caption("Income quartiles split the full workforce into four equal-sized groups by monthly "
               "income. Income is strongly correlated with job level (r = 0.95), so these two "
               "charts show overlapping information.")

with t5:
    a, b = st.columns(2)
    with a:
        chart("AgeGroup", "Attrition rate by age group")
    with b:
        chart("MaritalStatus", "Attrition rate by marital status")
    chart("Gender", "Attrition rate by gender", height=320)

with t6:
    dims = {**FILTERS, "WorkLifeBalance": "Work-life balance", "PromotionGroup": "Years since promotion",
            "IncomeBand": "Income quartile", "JobLevel": "Job level",
            "EnvironmentSatisfaction": "Environment satisfaction"}
    dim = st.selectbox("Group employees by", list(dims), format_func=lambda c: dims[c])
    table = rate_by(filtered, dim, RATING_LABELS.get(dim)).rename(
        columns={"Group": dims[dim], "Rate": "Attrition rate (%)"})
    st.dataframe(
        table, hide_index=True,
        column_config={"Attrition rate (%)": st.column_config.ProgressColumn(
            "Attrition rate (%)", format="%.1f%%", min_value=0, max_value=100)},
    )
    st.download_button("Download this table (CSV)", table.to_csv(index=False).encode("utf-8"),
                       file_name=f"attrition_by_{dim}.csv", mime="text/csv",
                       icon=":material/download:")
