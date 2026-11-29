"""
Employee Attrition Analysis and HR Retention Dashboard
Run with: streamlit run app.py

Uses the existing cleaned IBM HR dataset and saved Logistic Regression pipeline.
The dashboard displays a focused set of attrition-related factors while retaining
the complete feature row required by the already-trained model.
"""
from pathlib import Path
import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Employee Attrition Analysis and HR Retention Dashboard",
    page_icon="📊", layout="wide", initial_sidebar_state="expanded"
)
ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "processed" / "employee_attrition_cleaned.csv"
MODEL_PATH = ROOT / "models" / "employee_attrition_model.pkl"
TARGET = "Attrition"
ID_COLUMN = "EmployeeNumber"
THRESHOLD = 0.40

st.markdown("""
<style>
.stApp { background: #f6f8fc; }
section[data-testid="stSidebar"] { background: #14243b; }
section[data-testid="stSidebar"] * { color: #f3f6fc !important; }
.block-container { padding-top: 1.6rem; padding-bottom: 2.5rem; }
.hero { background: linear-gradient(115deg,#14243b,#24527a); padding:1.5rem 1.8rem;
border-radius:16px; color:white; margin-bottom:1.2rem; }
.hero h1 { color:white; font-size:1.8rem; margin:0; }
.hero p { color:#e0eaf5; margin:.4rem 0 0; }
div[data-testid="stMetric"] { background:white; border:1px solid #e7ebf2;
padding:14px 16px; border-radius:12px; }
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner="Loading employee dataset...")
def load_data(path):
    data = pd.read_csv(path)
    data[TARGET] = data[TARGET].astype(str).str.strip()
    return data

@st.cache_resource(show_spinner="Loading trained Logistic Regression model...")
def load_model(path):
    return joblib.load(path)

if not DATA_PATH.exists() or not MODEL_PATH.exists():
    st.error("A required project file is missing.")
    st.write("Required files:")
    st.code(str(DATA_PATH))
    st.code(str(MODEL_PATH))
    st.info("Keep app.py in the project root, the cleaned CSV in data/processed/, and the trained model in models/.")
    st.stop()

df = load_data(str(DATA_PATH))
model = load_model(str(MODEL_PATH))
if hasattr(model, "feature_names_in_"):
    model_features = list(model.feature_names_in_)
else:
    model_features = [c for c in df.columns if c not in [TARGET, ID_COLUMN]]
missing = [c for c in model_features if c not in df.columns]
if missing:
    st.error(f"The saved model expects columns missing from the dataset: {missing}")
    st.stop()

def attrition_rate(frame):
    return 0.0 if frame.empty else float(frame[TARGET].eq("Yes").mean() * 100)

def group_rates(frame, column):
    return (frame.groupby(column, dropna=False)[TARGET]
            .agg(employees="count", attrition_rate=lambda x: (x == "Yes").mean() * 100)
            .reset_index().sort_values("attrition_rate", ascending=False))

def estimate_for_employee(row):
    model_input = pd.DataFrame([{feature: row[feature] for feature in model_features}])
    probabilities = model.predict_proba(model_input)[0]
    classes = list(model.classes_)
    positive_index = classes.index(1) if 1 in classes else classes.index("Yes")
    return float(probabilities[positive_index])

def retention_actions(row):
    actions = []
    if str(row.get("OverTime", "No")) == "Yes":
        actions.append(("Review workload and overtime", "Discuss workload, check recurring overtime and consider redistributing tasks."))
    if int(row.get("JobSatisfaction", 4)) <= 2:
        actions.append(("Understand job satisfaction", "Arrange a confidential one-to-one conversation and agree on practical improvements."))
    if int(row.get("EnvironmentSatisfaction", 4)) <= 2:
        actions.append(("Improve the work environment", "Ask about team support, tools, communication and day-to-day working conditions."))
    if int(row.get("WorkLifeBalance", 4)) <= 2:
        actions.append(("Support work-life balance", "Review scheduling, workload expectations and available flexibility."))
    if int(row.get("YearsAtCompany", 0)) <= 2:
        actions.append(("Strengthen early-tenure support", "Offer a mentor, structured onboarding and regular check-ins."))
    if not actions:
        actions.append(("Maintain regular engagement", "Continue periodic check-ins and ask what would help the employee stay motivated."))
    return actions

def show_action_cards(actions):
    for title, description in actions:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.write(description)

with st.sidebar:
    st.markdown("## 📊 Employee Attrition")
    st.caption("Analysis and HR Retention Dashboard")
    page = st.radio("NAVIGATION", [
        "Dashboard Overview", "Attrition Insights",
        "HR Retention Recommendations", "Employee Risk Assessment",
        "About the Project"
    ])
    st.divider()
    st.caption("Main factors explored")
    for item in ["Overtime", "Job satisfaction", "Years at company",
                 "Work environment", "Work-life balance"]:
        st.write(item)

st.markdown("""
<div class="hero">
<h1>Employee Attrition Analysis and HR Retention Dashboard</h1>
<p>Understanding employee attrition and supporting better HR retention decisions.</p>
</div>
""", unsafe_allow_html=True)

total = len(df)
leavers = int(df[TARGET].eq("Yes").sum())
stayers = int(df[TARGET].eq("No").sum())
overall = attrition_rate(df)

if page == "Dashboard Overview":
    st.subheader("Dashboard Overview")
    st.write("A simple summary of employee attrition and the main patterns in the dataset.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total employees", f"{total:,}")
    c2.metric("Employees who left", f"{leavers:,}")
    c3.metric("Employees who stayed", f"{stayers:,}")
    c4.metric("Overall attrition rate", f"{overall:.1f}%")
    left, right = st.columns(2)
    with left:
        counts = df[TARGET].value_counts().rename_axis("Attrition").reset_index(name="Employees")
        fig = px.pie(counts, names="Attrition", values="Employees", hole=.58,
                     title="Employee attrition distribution", color="Attrition",
                     color_discrete_map={"Yes":"#df716d","No":"#3977ad"})
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        department_rates = group_rates(df, "Department")
        fig = px.bar(department_rates, x="Department", y="attrition_rate",
                     title="Attrition rate by department",
                     labels={"attrition_rate":"Attrition rate (%)"},
                     text=department_rates["attrition_rate"].map(lambda x:f"{x:.1f}%"))
        fig.update_traces(marker_color="#3977ad", textposition="outside")
        fig.update_layout(yaxis_title="Attrition rate (%)")
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Key attrition patterns")
    overtime = group_rates(df, "OverTime")
    satisfaction = group_rates(df, "JobSatisfaction")
    overtime_yes = overtime.loc[overtime["OverTime"].eq("Yes"), "attrition_rate"]
    low_satisfaction = satisfaction.loc[satisfaction["JobSatisfaction"].eq(1), "attrition_rate"]
    short_tenure_rate = attrition_rate(df[df["YearsAtCompany"].le(2)])
    a, b, c = st.columns(3)
    a.metric("Overtime: Yes", f"{overtime_yes.iloc[0]:.1f}%" if not overtime_yes.empty else "N/A")
    b.metric("Job satisfaction: 1", f"{low_satisfaction.iloc[0]:.1f}%" if not low_satisfaction.empty else "N/A")
    c.metric("Tenure: 0–2 years", f"{short_tenure_rate:.1f}%")
    st.caption("These are patterns observed in this sample dataset. They show associations, not proof that a factor causes an employee to leave.")

elif page == "Attrition Insights":
    st.subheader("Attrition Insights")
    st.write("Explore how attrition differs across a few selected workforce factors.")
    f1, f2 = st.columns(2)
    departments = ["All"] + sorted(df["Department"].dropna().unique().tolist())
    overtime_options = ["All"] + sorted(df["OverTime"].dropna().unique().tolist())
    selected_department = f1.selectbox("Department", departments)
    selected_overtime = f2.selectbox("Overtime", overtime_options)
    filtered = df.copy()
    if selected_department != "All":
        filtered = filtered[filtered["Department"] == selected_department]
    if selected_overtime != "All":
        filtered = filtered[filtered["OverTime"] == selected_overtime]
    m1, m2, m3 = st.columns(3)
    m1.metric("Employees in selection", f"{len(filtered):,}")
    m2.metric("Employees who left", f"{int(filtered[TARGET].eq('Yes').sum()):,}")
    m3.metric("Attrition rate", f"{attrition_rate(filtered):.1f}%")
    if filtered.empty:
        st.warning("No employees match these selections.")
    else:
        left, right = st.columns(2)
        with left:
            sat = group_rates(filtered, "JobSatisfaction")
            sat["JobSatisfaction"] = sat["JobSatisfaction"].astype(str)
            fig = px.bar(sat, x="JobSatisfaction", y="attrition_rate",
                         title="Attrition by job satisfaction",
                         labels={"JobSatisfaction":"Job satisfaction level","attrition_rate":"Attrition rate (%)"},
                         text=sat["attrition_rate"].map(lambda x:f"{x:.1f}%"))
            fig.update_traces(marker_color="#3977ad", textposition="outside")
            st.plotly_chart(fig, use_container_width=True)
        with right:
            tenure = filtered.copy()
            tenure["Tenure group"] = pd.cut(tenure["YearsAtCompany"],
                bins=[-1,2,5,10,float("inf")],
                labels=["0–2 years","3–5 years","6–10 years","Above 10 years"])
            tenure_rates = group_rates(tenure, "Tenure group")
            fig = px.bar(tenure_rates, x="Tenure group", y="attrition_rate",
                         title="Attrition by years at company",
                         labels={"attrition_rate":"Attrition rate (%)"},
                         text=tenure_rates["attrition_rate"].map(lambda x:f"{x:.1f}%"))
            fig.update_traces(marker_color="#20a08a", textposition="outside")
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("**Summary by department**")
        dept = group_rates(filtered, "Department").rename(
            columns={"employees":"Employees","attrition_rate":"Attrition rate (%)"})
        dept["Attrition rate (%)"] = dept["Attrition rate (%)"].round(2)
        st.dataframe(dept, use_container_width=True, hide_index=True)

elif page == "HR Retention Recommendations":
    st.subheader("HR Retention Recommendations")
    st.write("The dataset highlights areas HR can review. These are practical suggestions for discussion and follow-up, not guaranteed ways to prevent attrition.")
    overtime_rates = group_rates(df, "OverTime").set_index("OverTime")
    satisfaction_rates = group_rates(df, "JobSatisfaction").set_index("JobSatisfaction")
    short_tenure_rate = attrition_rate(df[df["YearsAtCompany"].le(2)])
    overtime_rate = float(overtime_rates.loc["Yes","attrition_rate"]) if "Yes" in overtime_rates.index else 0
    low_sat_rate = float(satisfaction_rates.loc[1,"attrition_rate"]) if 1 in satisfaction_rates.index else 0
    st.markdown("### What the sample data highlights")
    c1, c2, c3 = st.columns(3)
    c1.metric("Attrition with overtime", f"{overtime_rate:.1f}%")
    c2.metric("Attrition at satisfaction level 1", f"{low_sat_rate:.1f}%")
    c3.metric("Attrition in first 2 years", f"{short_tenure_rate:.1f}%")
    st.markdown("### Possible actions for HR")
    show_action_cards([
        ("Review overtime and workload","Check repeated overtime, discuss workload with teams and consider redistributing tasks."),
        ("Listen to employee feedback","Conduct confidential one-to-one conversations and use feedback to identify workplace concerns."),
        ("Improve the work environment","Review team support, manager communication, tools and day-to-day working conditions."),
        ("Support work-life balance","Explore flexible scheduling and realistic workload expectations where practical."),
        ("Strengthen onboarding and mentoring","Pair newer employees with mentors and schedule regular check-ins during their first years."),
        ("Discuss growth and development","Ask employees about career goals and provide clear information about learning and internal opportunities.")
    ])
    st.info("Use these recommendations as starting points for conversations. The observed dataset patterns do not establish why a particular employee may leave.")

elif page == "Employee Risk Assessment":
    st.subheader("Employee Risk Assessment")
    st.write(
        "Enter the employee's details below. The trained Logistic Regression model "
        "will estimate the likelihood of attrition and suggest possible HR follow-up actions."
    )

    # The saved model was trained with the full feature set. The form therefore
    # collects all model inputs, while keeping them organized into simple sections.
    field_groups = {
        "Personal and background details": [
            "Age", "Gender", "MaritalStatus", "Education", "EducationField"
        ],
        "Job and work details": [
            "Department", "JobRole", "JobLevel", "BusinessTravel",
            "DistanceFromHome", "OverTime"
        ],
        "Satisfaction and workplace experience": [
            "JobSatisfaction", "EnvironmentSatisfaction", "JobInvolvement",
            "RelationshipSatisfaction", "WorkLifeBalance"
        ],
        "Experience and compensation": [
            "TotalWorkingYears", "YearsAtCompany", "YearsInCurrentRole",
            "YearsSinceLastPromotion", "YearsWithCurrManager",
            "NumCompaniesWorked", "MonthlyIncome", "MonthlyRate",
            "DailyRate", "HourlyRate", "PercentSalaryHike",
            "StockOptionLevel", "TrainingTimesLastYear", "PerformanceRating"
        ]
    }

    labels = {
        "Age": "Age (years)",
        "Gender": "Gender",
        "MaritalStatus": "Marital status",
        "Education": "Education level (1–5)",
        "EducationField": "Education field",
        "Department": "Department",
        "JobRole": "Job role",
        "JobLevel": "Job level (1–5)",
        "BusinessTravel": "Business travel frequency",
        "DistanceFromHome": "Distance from home (dataset units)",
        "OverTime": "Works overtime?",
        "JobSatisfaction": "Job satisfaction (1 = low, 4 = high)",
        "EnvironmentSatisfaction": "Environment satisfaction (1 = low, 4 = high)",
        "JobInvolvement": "Job involvement (1 = low, 4 = high)",
        "RelationshipSatisfaction": "Relationship satisfaction (1 = low, 4 = high)",
        "WorkLifeBalance": "Work-life balance (1 = low, 4 = high)",
        "TotalWorkingYears": "Total working years",
        "YearsAtCompany": "Years at this company",
        "YearsInCurrentRole": "Years in current role",
        "YearsSinceLastPromotion": "Years since last promotion",
        "YearsWithCurrManager": "Years with current manager",
        "NumCompaniesWorked": "Number of companies worked",
        "MonthlyIncome": "Monthly income",
        "MonthlyRate": "Monthly rate",
        "DailyRate": "Daily rate",
        "HourlyRate": "Hourly rate",
        "PercentSalaryHike": "Percent salary hike",
        "StockOptionLevel": "Stock option level",
        "TrainingTimesLastYear": "Training sessions last year",
        "PerformanceRating": "Performance rating"
    }

    input_values = {}
    with st.form("employee_risk_form"):
        st.markdown("Fill in the employee details. Fields are grouped to make the form easier to complete.")
        for group_name, columns in field_groups.items():
            with st.expander(group_name, expanded=(group_name == "Personal and background details")):
                available = [c for c in columns if c in model_features]
                widget_cols = st.columns(2)
                for i, column in enumerate(available):
                    target_col = widget_cols[i % 2]
                    series = df[column].dropna()
                    label = labels.get(column, column)
                    if pd.api.types.is_object_dtype(df[column]) or df[column].nunique(dropna=True) <= 10:
                        options = sorted(series.unique().tolist(), key=lambda value: str(value))
                        default_index = 0
                        if column == "OverTime" and "No" in options:
                            default_index = options.index("No")
                        elif column == "BusinessTravel" and "Travel_Rarely" in options:
                            default_index = options.index("Travel_Rarely")
                        input_values[column] = target_col.selectbox(
                            label, options, index=default_index, key=f"risk_{column}"
                        )
                    else:
                        minimum = int(series.min())
                        maximum = int(series.max())
                        median = int(series.median())
                        input_values[column] = target_col.number_input(
                            label, min_value=minimum, max_value=maximum,
                            value=median, step=1, key=f"risk_{column}"
                        )

        submitted = st.form_submit_button("Predict employee attrition risk", type="primary", use_container_width=True)

    if submitted:
        missing_inputs = [feature for feature in model_features if feature not in input_values]
        if missing_inputs:
            st.error(f"Some model inputs are not included in the form: {missing_inputs}")
        else:
            employee_input = pd.DataFrame(
                [{feature: input_values[feature] for feature in model_features}]
            )
            probability = float(model.predict_proba(employee_input)[0][
                list(model.classes_).index(1) if 1 in list(model.classes_) else list(model.classes_).index("Yes")
            ])
            stay_probability = 1 - probability

            st.markdown("### Prediction result")
            result_left, result_right = st.columns(2)
            result_left.metric("Estimated likelihood of leaving", f"{probability:.1%}")
            result_right.metric("Estimated likelihood of staying", f"{stay_probability:.1%}")

            if probability >= THRESHOLD:
                st.error("At Risk of Leaving (model estimate)")
                st.write("The estimated attrition probability is at or above the review threshold.")
            else:
                st.success("Likely to Stay (model estimate)")
                st.write("The estimated attrition probability is below the review threshold.")

            st.progress(min(max(probability, 0.0), 1.0))
            st.caption(
                f"Review threshold: {THRESHOLD:.0%}. This is a model-based estimate, "
                "not a certainty or a judgement about the employee."
            )

            st.markdown("### Possible retention techniques for HR")
            show_action_cards(retention_actions(input_values))
            st.info(
                "Discuss these suggestions with the employee and consider their preferences. "
                "Do not use this prediction alone to make hiring, firing, promotion or disciplinary decisions."
            )

elif page == "About the Project":
    st.subheader("About the Project")
    st.write("This project analyzes employee attrition patterns and presents practical retention suggestions to support HR decision-making.")
    st.markdown("### Problem statement")
    st.write("Analyze overtime, job satisfaction and tenure drivers using statistical tests, train a Logistic Regression model, and develop an HR attrition risk and retention decision-support dashboard.")
    st.markdown("### Dataset")
    st.write("IBM HR Analytics Employee Attrition Dataset (public sample dataset from Kaggle).")
    st.markdown("### Main factors shown in this dashboard")
    st.markdown("- Overtime\n- Job satisfaction\n- Years at company\n- Environment satisfaction\n- Work-life balance")
    st.markdown("### Technologies")
    st.write("Python, Pandas, NumPy, Scikit-learn, Plotly, SciPy and Streamlit.")
    st.markdown("### Project workflow")
    st.write("Data understanding → Data cleaning → Exploratory analysis → Statistical testing → Feature preparation → Logistic Regression → HR dashboard.")
    st.warning("This project uses a public sample dataset, not live employee records. Statistical associations do not prove causation. Model estimates can be wrong and should only support human review, never automated hiring, firing, promotion or disciplinary decisions.")

st.divider()
st.caption("Employee Attrition Analysis and HR Retention Dashboard | Educational project | Human review required")
