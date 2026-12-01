"""
recommendations.py — Transparent, rule-based retention suggestions.

How it works:
Each rule checks one simple condition on the employee profile (for example
"OverTime is Yes"). If the condition is true, the suggestion is shown,
together with the attrition rate observed in the dataset for employees who
meet the same condition, compared with everyone else.

These rules are NOT produced by the model and are NOT proven solutions.
They are prompts for HR to investigate, written so anyone can check them.
"""

from src.analytics import group_rate

RULES = [
    {
        "id": "overtime",
        "factor": "Overtime",
        "trigger": "This employee works overtime.",
        "condition": lambda p: p["OverTime"] == "Yes",
        "group": lambda df: df["OverTime"] == "Yes",
        "group_name": "employees working overtime",
        "action": "Review workload distribution, staffing levels and how often overtime is needed in this team.",
        "follow_up": "Discuss workload in the next one-to-one; check whether overtime is temporary or ongoing.",
        "metric": "Average monthly overtime hours; share of the team working overtime.",
    },
    {
        "id": "job_satisfaction",
        "factor": "Low job satisfaction",
        "trigger": "Job satisfaction is rated Low or Medium (1–2).",
        "condition": lambda p: p["JobSatisfaction"] <= 2,
        "group": lambda df: df["JobSatisfaction"] <= 2,
        "group_name": "employees with job satisfaction of 1–2",
        "action": "Offer a confidential conversation or pulse survey to understand what affects satisfaction.",
        "follow_up": "Agree on one or two concrete changes and revisit them within a quarter.",
        "metric": "Job satisfaction score in the next survey cycle.",
    },
    {
        "id": "environment",
        "factor": "Low environment satisfaction",
        "trigger": "Environment satisfaction is rated Low or Medium (1–2).",
        "condition": lambda p: p["EnvironmentSatisfaction"] <= 2,
        "group": lambda df: df["EnvironmentSatisfaction"] <= 2,
        "group_name": "employees with environment satisfaction of 1–2",
        "action": "Gather feedback on the physical and team working environment.",
        "follow_up": "Share what was heard and which changes are planned.",
        "metric": "Environment satisfaction score; number of workplace issues raised and resolved.",
    },
    {
        "id": "work_life",
        "factor": "Poor work-life balance",
        "trigger": "Work-life balance is rated Bad (1).",
        "condition": lambda p: p["WorkLifeBalance"] == 1,
        "group": lambda df: df["WorkLifeBalance"] == 1,
        "group_name": "employees rating work-life balance as Bad",
        "action": "Review scheduling, flexibility options and workload expectations.",
        "follow_up": "Check in after any schedule change to see whether it helped.",
        "metric": "Work-life balance score; use of flexible-work options.",
    },
    {
        "id": "short_tenure",
        "factor": "Short tenure",
        "trigger": "The employee has been at the company for 2 years or less.",
        "condition": lambda p: p["YearsAtCompany"] <= 2,
        "group": lambda df: df["YearsAtCompany"] <= 2,
        "group_name": "employees with 0–2 years at the company",
        "action": "Review onboarding support and consider pairing with a mentor or buddy.",
        "follow_up": "Hold structured check-ins at regular intervals during the first two years.",
        "metric": "Early-tenure retention rate; onboarding feedback scores.",
    },
    {
        "id": "promotion",
        "factor": "Long time since last promotion",
        "trigger": "The last promotion was 5 or more years ago.",
        "condition": lambda p: p["YearsSinceLastPromotion"] >= 5,
        "group": lambda df: df["YearsSinceLastPromotion"] >= 5,
        "group_name": "employees whose last promotion was 5+ years ago",
        "action": "Discuss career goals and explore development, stretch projects or growth paths.",
        "follow_up": "Create a written development plan with review dates.",
        "metric": "Development plan in place; internal moves or promotions.",
    },
    {
        "id": "travel",
        "factor": "Frequent business travel",
        "trigger": "The employee travels frequently for work.",
        "condition": lambda p: p["BusinessTravel"] == "Travel_Frequently",
        "group": lambda df: df["BusinessTravel"] == "Travel_Frequently",
        "group_name": "employees who travel frequently",
        "action": "Review whether travel can be shared, reduced or replaced with remote meetings.",
        "follow_up": "Ask the employee how travel affects their workload and personal time.",
        "metric": "Travel days per quarter.",
    },
    {
        "id": "involvement",
        "factor": "Low job involvement",
        "trigger": "Job involvement is rated Low (1).",
        "condition": lambda p: p["JobInvolvement"] == 1,
        "group": lambda df: df["JobInvolvement"] == 1,
        "group_name": "employees with job involvement of 1",
        "action": "Explore whether responsibilities match the employee's skills and interests.",
        "follow_up": "Agree on goals that give more ownership or visibility.",
        "metric": "Job involvement rating; goal completion.",
    },
]


def build_recommendations(profile: dict, df) -> list:
    """Return the rules that apply to this profile, with dataset evidence attached."""
    results = []
    for rule in RULES:
        if not rule["condition"](profile):
            continue
        evidence = group_rate(df, rule["group"](df))
        results.append({**rule, **evidence})
    return results


# Short HR-action notes for the Retention Simulator, per adjustable input
SIMULATOR_ACTIONS = {
    "OverTime": "Workload review, extra staffing or redistribution of tasks.",
    "BusinessTravel": "Reduce or share travel; use remote meetings where possible.",
    "JobSatisfaction": "Confidential feedback and follow-up on what affects satisfaction.",
    "EnvironmentSatisfaction": "Improve the team or physical working environment.",
    "WorkLifeBalance": "Flexible scheduling and realistic workload expectations.",
    "JobInvolvement": "Give more ownership, visibility or better-matched responsibilities.",
    "RelationshipSatisfaction": "Support team relationships and manager communication.",
    "MonthlyIncome": "Compensation review against role and market (note: income is closely tied to job level).",
    "PercentSalaryHike": "Review the size of the next salary increase.",
    "StockOptionLevel": "Review eligibility for stock options or long-term incentives.",
    "YearsSinceLastPromotion": "Career progression review or promotion consideration.",
    "TrainingTimesLastYear": "Offer additional training or learning opportunities.",
}
