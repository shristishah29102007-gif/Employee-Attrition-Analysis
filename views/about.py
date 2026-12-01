"""Page 6 — About & Methodology."""

import streamlit as st

from src.charts import confusion_matrix_chart
from src.config import MODEL_METRICS as M, DECISION_THRESHOLD, TAGLINE
from src.styles import page_header, section, card, kpi_card

page_header(
    "About & Methodology",
    f"{TAGLINE} How PeoplePulse was built, how well the model performs, and how it should "
    "(and should not) be used.",
)

t1, t2, t3, t4 = st.tabs(["Project", "Methodology", "Model performance", "Limitations & responsible use"])

# ---------------------------------------------------------------- Project
with t1:
    a, b = st.columns([1.4, 1])
    with a:
        card("Project overview",
             "<p>PeoplePulse is an academic HR decision-support prototype. It analyses employee "
             "attrition patterns, tests the evidence for key drivers (overtime, job satisfaction and "
             "tenure), estimates attrition risk with a Logistic Regression model, and lets HR explore "
             "hypothetical retention scenarios.</p>"
             "<p><b>Problem statement:</b> Analyse overtime, job satisfaction and tenure drivers using "
             "Chi-Square tests and t-tests, train a Logistic Regression model, and deploy an HR "
             "attrition risk and retention simulator.</p>")
    with b:
        card("Dataset",
             "<p><b>IBM HR Analytics Employee Attrition</b> dataset, from Kaggle.</p>"
             "<p>A publicly available <b>sample / synthetic</b> dataset. It is not real confidential "
             "employee data from IBM.</p>"
             '<p><a href="https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset" '
             'target="_blank">View on Kaggle ↗</a></p>', "accent")
    k = st.columns(4)
    for col, (label, value) in zip(k, [("Employees", "1,470"), ("Columns after cleaning", "32"),
                                       ("Model inputs", "30"), ("Attrition rate", "16.12%")]):
        with col:
            kpi_card(label, value)

# ---------------------------------------------------------------- Methodology
with t2:
    steps = [
        ("1 · Data understanding",
         "Loaded the original CSV (1,470 rows × 35 columns): 26 integer and 9 text columns, "
         "no missing values, no duplicate records. 237 employees left (16.12%) and 1,233 stayed."),
        ("2 · Data cleaning",
         "Checked data types, category consistency, negative values, rating ranges, EmployeeNumber "
         "uniqueness and tenure logic. Removed three constant columns (EmployeeCount, Over18, "
         "StandardHours). Result: 1,470 rows × 32 columns."),
        ("3 · Exploratory analysis & statistical tests",
         "Univariate, categorical, numerical, correlation and multivariate analysis. Chi-Square tests "
         "of independence for overtime and job satisfaction; Welch's two-sample t-test for years at "
         "company. Tenure grouped into 0–2, 3–5, 6–10 and 10+ years."),
        ("4 · Feature engineering",
         "Separated the target (Attrition: No = 0, Yes = 1) and dropped EmployeeNumber. 30 inputs: 23 "
         "numerical (StandardScaler) and 7 categorical (OneHotEncoder, first category dropped), "
         "combined in a ColumnTransformer → 44 encoded features. Stratified 80/20 split "
         "(1,176 train / 294 test, random_state = 42)."),
        ("5 · Model development",
         "Compared Logistic Regression (plain, balanced, GridSearchCV), Decision Tree, Random Forest "
         "and Balanced Random Forest. Selected Logistic Regression (C = 1, class_weight = None, "
         "max_iter = 1000, random_state = 42) with a decision threshold of 0.4 chosen through "
         "validation experiments. Saved as a single scikit-learn Pipeline (preprocessing + model) "
         "with Joblib, using scikit-learn 1.6.1."),
        ("6 · Application",
         "This Streamlit app passes the 30 original inputs to the saved Pipeline, which does all "
         "scaling and encoding itself, then applies the 0.4 threshold to the class-1 probability."),
    ]
    for title, body in steps:
        card(title, f"<p>{body}</p>")

# ---------------------------------------------------------------- Performance
with t3:
    cm = M["confusion_matrix"]
    k = st.columns(4)
    with k[0]:
        kpi_card("Accuracy", f"{M['accuracy'] * 100:.2f}%", "All predictions", "navy")
    with k[1]:
        kpi_card("Precision (left)", f"{M['precision_yes']:.2f}", "Flagged who actually left", "teal")
    with k[2]:
        kpi_card("Recall (left)", f"{M['recall_yes']:.2f}", f"{cm['tp']} of {M['support_yes']} leavers found", "red")
    with k[3]:
        kpi_card("F1-score (left)", f"{M['f1_yes']:.2f}", "Balance of precision & recall", "amber")
    st.write("")
    a, b = st.columns([1.2, 1])
    with a:
        st.plotly_chart(confusion_matrix_chart(cm["tn"], cm["fp"], cm["fn"], cm["tp"]))
    with b:
        st.markdown("**Classification report (test set)**")
        st.dataframe(
            [
                {"Class": "Attrition = No", "Precision": M["precision_no"], "Recall": M["recall_no"],
                 "F1-score": M["f1_no"], "Support": M["support_no"]},
                {"Class": "Attrition = Yes", "Precision": M["precision_yes"], "Recall": M["recall_yes"],
                 "F1-score": M["f1_yes"], "Support": M["support_yes"]},
            ],
            hide_index=True,
        )
        st.markdown(
            "**Reading this honestly:** accuracy looks high mainly because most employees stay. "
            f"For the group that matters most, leavers, the model found {cm['tp']} of "
            f"{M['support_yes']} and **missed {cm['fn']}**. When it does flag someone, it is right "
            f"about {M['precision_yes'] * 100:.0f}% of the time."
        )

# ---------------------------------------------------------------- Limitations
with t4:
    card("Model limitations", f"""
<ul>
<li><b>Low recall for leavers (≈ 43%).</b> The model misses more leavers than it catches at the
{DECISION_THRESHOLD} threshold. A low score is not reassurance.</li>
<li><b>Test set not fully independent.</b> The test set was inspected during earlier
experiments, so it is not a completely untouched holdout and the reported figures may be slightly
optimistic.</li>
<li><b>Small, sample dataset.</b> 1,470 synthetic records with 237 leavers. Results may not apply
to any real organisation.</li>
<li><b>Associations, not causes.</b> Neither the statistical tests nor the model show why people
leave. Simulated changes are model behaviour, not intervention effects.</li>
<li><b>Correlated inputs.</b> Job level and income (r = 0.95) and the tenure variables overlap,
so individual input effects should not be over-interpreted.</li>
<li><b>Point-in-time snapshot.</b> The data has no time dimension, so it cannot capture changes
in an employee's situation.</li>
</ul>""", "amber")
    card("Responsible use", """
<ul>
<li>Use estimates to <b>start supportive conversations</b>, never to make decisions about pay,
promotion, performance or dismissal.</li>
<li>Always combine the estimate with <b>human judgement</b> and context the model cannot see.</li>
<li>Do not use sensitive attributes such as gender, age or marital status to treat people
differently. They are present in the dataset and the model inputs, which is itself a
fairness risk that a real deployment would need to review.</li>
<li>Keep any real employee data <b>confidential</b> and follow local privacy law.</li>
<li>Re-validate the model on an organisation's own data before any real use.</li>
</ul>""", "red")
    st.caption("PeoplePulse · Academic project · Built with Python, pandas, scikit-learn, Plotly and Streamlit.")
