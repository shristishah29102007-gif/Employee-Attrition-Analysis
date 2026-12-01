"""
config.py — One place for every fixed value the app uses.

Why this file exists:
If the threshold, a file path or a statistical result is typed in several
pages, they can drift apart. Keeping them here means every page reads the
same value, and a change is made once.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# File paths (relative to the project root, so they work locally AND on
# Streamlit Community Cloud)
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "employee_attrition_cleaned.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "employee_attrition_model.pkl"

# ---------------------------------------------------------------------------
# Product identity
# ---------------------------------------------------------------------------
APP_NAME = "PeoplePulse"
APP_SUBTITLE = "HR Analytics & Retention Intelligence"
TAGLINE = "Turning Workforce Data into Better Retention Decisions."

# ---------------------------------------------------------------------------
# Model settings
# The threshold is NOT stored inside the .pkl file, so the app must set it.
# ---------------------------------------------------------------------------
TARGET = "Attrition"
ID_COLUMN = "EmployeeNumber"
DECISION_THRESHOLD = 0.4  # chosen in 05_model_development.ipynb

# The 30 inputs, in the exact order the saved Pipeline reports
# (model.feature_names_in_). Verified against the model on 2026-11-29.
MODEL_FEATURES = [
    "Age", "BusinessTravel", "DailyRate", "Department", "DistanceFromHome",
    "Education", "EducationField", "EnvironmentSatisfaction", "Gender",
    "HourlyRate", "JobInvolvement", "JobLevel", "JobRole", "JobSatisfaction",
    "MaritalStatus", "MonthlyIncome", "MonthlyRate", "NumCompaniesWorked",
    "OverTime", "PercentSalaryHike", "PerformanceRating",
    "RelationshipSatisfaction", "StockOptionLevel", "TotalWorkingYears",
    "TrainingTimesLastYear", "WorkLifeBalance", "YearsAtCompany",
    "YearsInCurrentRole", "YearsSinceLastPromotion", "YearsWithCurrManager",
]

CATEGORICAL_FEATURES = [
    "BusinessTravel", "Department", "EducationField", "Gender",
    "JobRole", "MaritalStatus", "OverTime",
]
NUMERICAL_FEATURES = [f for f in MODEL_FEATURES if f not in CATEGORICAL_FEATURES]

# ---------------------------------------------------------------------------
# Model performance (final test results from the notebook — do not edit
# unless the model is retrained)
# ---------------------------------------------------------------------------
MODEL_METRICS = {
    "accuracy": 0.867347,
    "confusion_matrix": {"tn": 236, "fp": 11, "fn": 27, "tp": 20},
    "precision_yes": 0.65,
    "recall_yes": 0.43,
    "f1_yes": 0.51,
    "precision_no": 0.90,
    "recall_no": 0.96,
    "f1_no": 0.93,
    "support_yes": 47,
    "support_no": 247,
}

# ---------------------------------------------------------------------------
# Statistical test results (from 03_exploratory_data_analysis.ipynb).
# The app displays these; it never recalculates or invents others.
# ---------------------------------------------------------------------------
STAT_TESTS = {
    "overtime": {
        "test": "Chi-Square test of independence",
        "statistic": 87.5643,
        "p_value": 8.1584e-21,
        "dof": 1,
    },
    "job_satisfaction": {
        "test": "Chi-Square test of independence",
        "statistic": 17.5051,
        "p_value": 0.0005563,
        "dof": 3,
    },
    "years_at_company": {
        "test": "Welch's independent two-sample t-test",
        "statistic": 5.2826,
        "p_value": 2.2859e-07,
        "mean_stayed": 7.3690,
        "mean_left": 5.1308,
    },
}

# Strongest correlations documented in the EDA notebook
TOP_CORRELATIONS = [
    ("JobLevel", "MonthlyIncome", 0.9503),
    ("YearsAtCompany", "YearsWithCurrManager", 0.7692),
    ("YearsAtCompany", "YearsInCurrentRole", 0.7588),
    ("Age", "TotalWorkingYears", 0.6804),
    ("TotalWorkingYears", "YearsAtCompany", 0.6281),
]

# ---------------------------------------------------------------------------
# Risk display bands.
# Only the 0.40 line comes from model validation. The 0.20 line simply splits
# "not flagged" into two easier-to-read bands, and the app says so.
# ---------------------------------------------------------------------------
RISK_BANDS = [
    {"label": "Lower estimated risk", "min": 0.0, "max": 0.20, "color": "green"},
    {"label": "Moderate estimated risk", "min": 0.20, "max": DECISION_THRESHOLD, "color": "amber"},
    {"label": "Higher estimated risk", "min": DECISION_THRESHOLD, "max": 1.01, "color": "red"},
]

# Readable names for the 30 inputs (used in forms, tables and charts)
FEATURE_LABELS = {
    "Age": "Age",
    "BusinessTravel": "Business travel",
    "DailyRate": "Daily rate",
    "Department": "Department",
    "DistanceFromHome": "Distance from home",
    "Education": "Education level",
    "EducationField": "Education field",
    "EnvironmentSatisfaction": "Environment satisfaction",
    "Gender": "Gender",
    "HourlyRate": "Hourly rate",
    "JobInvolvement": "Job involvement",
    "JobLevel": "Job level",
    "JobRole": "Job role",
    "JobSatisfaction": "Job satisfaction",
    "MaritalStatus": "Marital status",
    "MonthlyIncome": "Monthly income",
    "MonthlyRate": "Monthly rate",
    "NumCompaniesWorked": "Companies worked at",
    "OverTime": "Overtime",
    "PercentSalaryHike": "Salary hike (%)",
    "PerformanceRating": "Performance rating",
    "RelationshipSatisfaction": "Relationship satisfaction",
    "StockOptionLevel": "Stock option level",
    "TotalWorkingYears": "Total working years",
    "TrainingTimesLastYear": "Trainings last year",
    "WorkLifeBalance": "Work-life balance",
    "YearsAtCompany": "Years at company",
    "YearsInCurrentRole": "Years in current role",
    "YearsSinceLastPromotion": "Years since last promotion",
    "YearsWithCurrManager": "Years with current manager",
}

# ---------------------------------------------------------------------------
# Readable labels for the 1–4 / 1–5 rating columns (IBM dataset coding)
# ---------------------------------------------------------------------------
RATING_LABELS = {
    "EnvironmentSatisfaction": {1: "Low", 2: "Medium", 3: "High", 4: "Very High"},
    "JobSatisfaction": {1: "Low", 2: "Medium", 3: "High", 4: "Very High"},
    "RelationshipSatisfaction": {1: "Low", 2: "Medium", 3: "High", 4: "Very High"},
    "JobInvolvement": {1: "Low", 2: "Medium", 3: "High", 4: "Very High"},
    "WorkLifeBalance": {1: "Bad", 2: "Good", 3: "Better", 4: "Best"},
    "PerformanceRating": {1: "Low", 2: "Good", 3: "Excellent", 4: "Outstanding"},
    "Education": {1: "Below College", 2: "College", 3: "Bachelor",
                  4: "Master", 5: "Doctor"},
}

# ---------------------------------------------------------------------------
# Design system colours
# ---------------------------------------------------------------------------
COLORS = {
    "navy": "#0F1F3D",
    "navy_light": "#1C3160",
    "white": "#FFFFFF",
    "background": "#F5F7FB",
    "soft_blue": "#DCE6F5",
    "teal": "#0F9D9A",
    "green": "#2E9E5B",
    "amber": "#E0A100",
    "red": "#D64545",
    "text": "#1A2233",
    "muted": "#5B6578",
    "border": "#E3E8F0",
}

# Colours used for "Stayed" vs "Left" in every chart, so they never swap
ATTRITION_COLORS = {"No": COLORS["soft_blue"], "Yes": COLORS["red"]}
