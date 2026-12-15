import matplotlib
matplotlib.use("Agg")
from IPython.display import display

from pathlib import Path
import os
PROJECT_ROOT = Path(__file__).resolve().parent
if not (PROJECT_ROOT / "data_raw" / "nonprofit_financial_2024.xlsx").exists():
    if (PROJECT_ROOT.parent / "data_raw" / "nonprofit_financial_2024.xlsx").exists():
        PROJECT_ROOT = PROJECT_ROOT.parent
assert (PROJECT_ROOT / "data_raw" / "nonprofit_financial_2024.xlsx").exists(), "Run notebook from extracted project directory"
(PROJECT_ROOT / "data").mkdir(exist_ok=True)
(PROJECT_ROOT / "figures").mkdir(exist_ok=True)
(PROJECT_ROOT / "reports").mkdir(exist_ok=True)
print("Project directory:", PROJECT_ROOT)



print("Athar AI - Funding Intelligence")
print("Nonprofit Financial Data Analysis")



import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px

print("Athar AI libraries loaded successfully!")



file_path = str(PROJECT_ROOT / "data_raw" / "nonprofit_financial_2024.xlsx")

excel_file = pd.ExcelFile(file_path)

print("Athar AI - Available Sheets:")
print(excel_file.sheet_names)



revenue_data = pd.read_excel(
    file_path,
    sheet_name="4",
    header=None
)

print("Athar AI - Revenue Data")
display(revenue_data.head(15))



print("Revenue Data Shape:")
print(revenue_data.shape)

print("Revenue Data Rows:")
display(revenue_data.iloc[5:30, 0:5])



expenses_data = pd.read_excel(
    file_path,
    sheet_name="5",
    header=None
)

print("Athar AI - Expenses Data")
print("Shape:", expenses_data.shape)

display(expenses_data.iloc[5:30, 0:5])



revenue_clean = revenue_data.iloc[7:18, [3, 2]].copy()

revenue_clean.columns = ["Sector", "Revenue"]

revenue_clean["Revenue"] = pd.to_numeric(
    revenue_clean["Revenue"],
    errors="coerce"
)

print("Clean Revenue Data:")
display(revenue_clean)

print("Missing Values:")
print(revenue_clean.isnull().sum())



expenses_clean = expenses_data.iloc[7:18, [3, 2]].copy()

expenses_clean.columns = ["Sector", "Expenses"]

expenses_clean["Expenses"] = pd.to_numeric(
    expenses_clean["Expenses"],
    errors="coerce"
)

print("Clean Expenses Data:")
display(expenses_clean)

print("Missing Values:")
print(expenses_clean.isnull().sum())

print("Duplicate Sectors:")
print(expenses_clean["Sector"].duplicated().sum())



# Check duplicate sector names
assert not revenue_clean["Sector"].duplicated().any()
assert not expenses_clean["Sector"].duplicated().any()

# Merge revenue and expenses
athar_data = pd.merge(
    revenue_clean,
    expenses_clean,
    on="Sector",
    how="outer",
    validate="one_to_one",
    indicator=True
)

# Verify matching sectors
assert (athar_data["_merge"] == "both").all()

athar_data = athar_data.drop(columns="_merge")

# Calculate financial difference
athar_data["Balance"] = (
    athar_data["Revenue"] - athar_data["Expenses"]
)

print("Athar AI - Financial Dataset")
display(athar_data)

print("Number of sectors:", len(athar_data))



# Official totals from the source workbook
official_revenue = float(revenue_data.iloc[18, 2])
official_expenses = float(expenses_data.iloc[18, 2])

# Calculated totals
calculated_revenue = athar_data["Revenue"].sum()
calculated_expenses = athar_data["Expenses"].sum()

# Validate totals
assert np.isclose(calculated_revenue, official_revenue)
assert np.isclose(calculated_expenses, official_expenses)

print("Revenue validation: PASSED")
print("Expenses validation: PASSED")

print(f"Total Revenue: {calculated_revenue:,.2f} SAR")
print(f"Total Expenses: {calculated_expenses:,.2f} SAR")
print(f"Financial Difference: {athar_data['Balance'].sum():,.2f} SAR")



import os

os.makedirs(str(PROJECT_ROOT / "data"), exist_ok=True)

athar_data.to_csv(
    str(PROJECT_ROOT / "data" / "athar_financial_2024.csv"),
    index=False,
    encoding="utf-8-sig"
)

print("Clean dataset saved successfully!")
print("Dataset shape:", athar_data.shape)
print("Missing values:", athar_data.isnull().sum().sum())



# Level 4 - Revenue Analysis

top_revenue = athar_data.sort_values(
    by="Revenue",
    ascending=False
)

print("ATHAR AI - REVENUE ANALYSIS")

display(
    top_revenue[["Sector", "Revenue"]]
)

print("\nTop 3 Sectors by Revenue:")

display(
    top_revenue[["Sector", "Revenue"]].head(3)
)



# Level 4 - Expenses Analysis

top_expenses = athar_data.sort_values(
    by="Expenses",
    ascending=False
)

print("ATHAR AI - EXPENSES ANALYSIS")

display(
    top_expenses[["Sector", "Expenses"]]
)

print("\nTop 3 Sectors by Expenses:")

display(
    top_expenses[["Sector", "Expenses"]].head(3)
)



# Level 4 - Financial Balance Analysis

financial_analysis = athar_data.copy()

financial_analysis["Balance"] = (
    financial_analysis["Revenue"]
    - financial_analysis["Expenses"]
)

financial_analysis["Expense_Ratio"] = (
    financial_analysis["Expenses"]
    / financial_analysis["Revenue"]
) * 100

financial_analysis = financial_analysis.sort_values(
    by="Balance",
    ascending=False
)

print("ATHAR AI - FINANCIAL ANALYSIS")

display(
    financial_analysis[
        ["Sector", "Revenue", "Expenses",
         "Balance", "Expense_Ratio"]
    ].round(2)
)



# Level 4 - Financial Concentration Analysis

financial_analysis["Revenue_Share"] = (
    financial_analysis["Revenue"]
    / financial_analysis["Revenue"].sum()
) * 100

financial_analysis["Expense_Share"] = (
    financial_analysis["Expenses"]
    / financial_analysis["Expenses"].sum()
) * 100

print("ATHAR AI - FINANCIAL CONCENTRATION")

display(
    financial_analysis[
        ["Sector", "Revenue_Share", "Expense_Share"]
    ].sort_values(
        by="Revenue_Share",
        ascending=False
    ).round(2)
)

print("Top 3 Revenue Concentration:")

top3_share = (
    financial_analysis.nlargest(3, "Revenue")["Revenue"].sum()
    / financial_analysis["Revenue"].sum()
) * 100

print(f"{top3_share:.2f}%")



# Level 5 - Revenue Visualization

import os
import matplotlib.pyplot as plt

os.makedirs(str(PROJECT_ROOT / "figures"), exist_ok=True)

chart_data = financial_analysis.sort_values(
    by="Revenue",
    ascending=True
)

plt.figure(figsize=(12, 7))

plt.barh(
    chart_data["Sector"],
    chart_data["Revenue"] / 1_000_000_000,
    color="#159895"
)

plt.xlabel("Revenue (Billion SAR)")
plt.ylabel("Nonprofit Sector")
plt.title("Athar AI - Revenue by Sector (2024)")

plt.tight_layout()

plt.savefig(
    str(PROJECT_ROOT / "figures" / "revenue_by_sector.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()



# Level 5 - Revenue vs Expenses

chart_data = financial_analysis.sort_values(
    by="Revenue",
    ascending=True
)

import numpy as np

y = np.arange(len(chart_data))
bar_height = 0.35

plt.figure(figsize=(13, 8))

plt.barh(
    y - bar_height / 2,
    chart_data["Revenue"] / 1_000_000_000,
    bar_height,
    label="Revenue",
    color="#159895"
)

plt.barh(
    y + bar_height / 2,
    chart_data["Expenses"] / 1_000_000_000,
    bar_height,
    label="Expenses",
    color="#3B82F6"
)

plt.yticks(y, chart_data["Sector"])
plt.xlabel("Billion SAR")
plt.title("Athar AI - Revenue vs Expenses (2024)")
plt.legend()
plt.grid(axis="x", alpha=0.2)

plt.tight_layout()

plt.savefig(
    str(PROJECT_ROOT / "figures" / "revenue_vs_expenses.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()



# Level 5 - Financial Balance Visualization

balance_chart = financial_analysis.sort_values(
    by="Balance",
    ascending=True
)

colors = [
    "#16A34A" if value >= 0 else "#DC2626"
    for value in balance_chart["Balance"]
]

plt.figure(figsize=(13, 8))

plt.barh(
    balance_chart["Sector"],
    balance_chart["Balance"] / 1_000_000_000,
    color=colors
)

plt.axvline(0, color="black", linewidth=1)

plt.xlabel("Financial Difference (Billion SAR)")
plt.ylabel("Nonprofit Sector")
plt.title("Athar AI - Financial Balance by Sector (2024)")

plt.grid(axis="x", alpha=0.2)
plt.tight_layout()

plt.savefig(
    str(PROJECT_ROOT / "figures" / "financial_balance.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()



# Level 5 - Revenue Distribution Visualization

revenue_distribution = financial_analysis.sort_values(
    by="Revenue_Share",
    ascending=True
)

plt.figure(figsize=(13, 8))

bars = plt.barh(
    revenue_distribution["Sector"],
    revenue_distribution["Revenue_Share"],
    color="#159895"
)

plt.xlabel("Share of Total Revenue (%)")
plt.ylabel("Nonprofit Sector")
plt.title("Athar AI - Revenue Distribution by Sector (2024)")

plt.bar_label(
    bars,
    fmt="%.1f%%",
    padding=3
)

plt.xlim(
    0,
    revenue_distribution["Revenue_Share"].max() * 1.2
)

plt.grid(axis="x", alpha=0.2)
plt.tight_layout()

plt.savefig(
    str(PROJECT_ROOT / "figures" / "revenue_distribution.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()



# Level 6 - Financial Gap Analysis

funding_analysis = financial_analysis.copy()

negative_balance_sectors = funding_analysis[
    funding_analysis["Balance"] < 0
].copy()

negative_balance_sectors["Negative_Balance_SAR"] = (
    -negative_balance_sectors["Balance"]
)

negative_balance_sectors = negative_balance_sectors.sort_values(
    by="Negative_Balance_SAR",
    ascending=False
)

print("ATHAR AI - NEGATIVE FINANCIAL BALANCES")

display(
    negative_balance_sectors[
        ["Sector", "Revenue", "Expenses",
         "Negative_Balance_SAR", "Expense_Ratio"]
    ].round(2)
)

print(
    "Number of sectors with negative balances:",
    len(negative_balance_sectors)
)



# Level 6 - Financial Indicators

sector_indicators = funding_analysis.copy()

sector_indicators["Balance_Billion_SAR"] = (
    sector_indicators["Balance"] / 1_000_000_000
)

sector_indicators["Financial_Status"] = np.select(
    [
        sector_indicators["Balance"] < 0,
        sector_indicators["Balance"] > 0
    ],
    [
        "Expenses exceed revenue",
        "Revenue exceeds expenses"
    ],
    default="Balanced"
)

sector_indicators = sector_indicators.sort_values(
    by="Expense_Ratio",
    ascending=False
)

print("ATHAR AI - SECTOR FINANCIAL INDICATORS")

display(
    sector_indicators[
        [
            "Sector",
            "Expense_Ratio",
            "Balance_Billion_SAR",
            "Revenue_Share",
            "Financial_Status"
        ]
    ].round(2)
)



# Level 6 - Financial Review Priority

priority_analysis = sector_indicators.copy()

# Flag sectors where expenses exceed revenue
priority_analysis["Negative_Balance_Flag"] = (
    priority_analysis["Balance"] < 0
).astype(int)

# Calculate the financial difference as a percentage of revenue
priority_analysis["Balance_Gap_Percent"] = (
    np.maximum(
        priority_analysis["Expenses"] -
        priority_analysis["Revenue"],
        0
    )
    / priority_analysis["Revenue"]
) * 100

# Assign descriptive review categories
priority_analysis["Review_Category"] = np.select(
    [
        priority_analysis["Balance_Gap_Percent"] >= 20,
        priority_analysis["Balance_Gap_Percent"] > 0
    ],
    [
        "Higher review priority",
        "Review recommended"
    ],
    default="Routine monitoring"
)

priority_analysis = priority_analysis.sort_values(
    by="Balance_Gap_Percent",
    ascending=False
)

print("ATHAR AI - FINANCIAL REVIEW PRIORITY")

display(
    priority_analysis[
        [
            "Sector",
            "Balance_Gap_Percent",
            "Negative_Balance_Flag",
            "Review_Category"
        ]
    ].round(2)
)



# Level 6 - Financial Review Report

import os

os.makedirs(str(PROJECT_ROOT / "reports"), exist_ok=True)

review_report = priority_analysis[
    [
        "Sector",
        "Revenue",
        "Expenses",
        "Balance",
        "Expense_Ratio",
        "Revenue_Share",
        "Balance_Gap_Percent",
        "Review_Category"
    ]
].copy()

review_report.to_csv(
    str(PROJECT_ROOT / "reports" / "athar_financial_review.csv"),
    index=False,
    encoding="utf-8-sig"
)

print("ATHAR AI - FINANCIAL REVIEW REPORT")
print("Total sectors:", len(review_report))

print("\nReview categories:")
print(review_report["Review_Category"].value_counts())

print("\nReport saved successfully!")

display(review_report.round(2))



# Level 7 - AI Data Readiness Assessment

print("ATHAR AI - DATA READINESS ASSESSMENT")

total_records = len(athar_data)

total_features = athar_data.shape[1]

missing_values = athar_data.isnull().sum().sum()

unique_sectors = athar_data["Sector"].nunique()

print("Total Records:", total_records)
print("Total Features:", total_features)
print("Missing Values:", missing_values)
print("Unique Sectors:", unique_sectors)

if total_records < 30:
    print("\nAssessment: LIMITED DATA")
    print("Predictive ML is not recommended with this dataset alone.")
    print("Recommended approach: Explainable Scenario Analysis")
else:
    print("\nAssessment: Further ML feasibility testing required.")



# Level 7 - Explainable Scenario Analysis

scenario_data = athar_data.copy()

# Hypothetical revenue decrease
revenue_change = -0.10

# Calculate simulated revenue
scenario_data["Scenario_Revenue"] = (
    scenario_data["Revenue"] * (1 + revenue_change)
)

# Assume expenses remain unchanged
scenario_data["Scenario_Expenses"] = scenario_data["Expenses"]

# Calculate simulated financial balance
scenario_data["Scenario_Balance"] = (
    scenario_data["Scenario_Revenue"]
    - scenario_data["Scenario_Expenses"]
)

# Calculate impact compared with the original balance
scenario_data["Balance_Change"] = (
    scenario_data["Scenario_Balance"]
    - scenario_data["Balance"]
)

print("ATHAR AI - REVENUE SHOCK SCENARIO")
print("Scenario: Revenue decreases by 10%")
print("Assumption: Expenses remain unchanged")

display(
    scenario_data[
        [
            "Sector",
            "Balance",
            "Scenario_Balance",
            "Balance_Change"
        ]
    ].round(2)
)



# Level 7 - Multi-Scenario Analysis

scenarios = {
    "Baseline": (0, 0),
    "Revenue -10%": (-0.10, 0),
    "Revenue -20%": (-0.20, 0),
    "Expenses +10%": (0, 0.10)
}

scenario_results = []

for scenario_name, (revenue_change, expense_change) in scenarios.items():

    for _, sector in athar_data.iterrows():

        new_revenue = sector["Revenue"] * (1 + revenue_change)
        new_expenses = sector["Expenses"] * (1 + expense_change)

        new_balance = new_revenue - new_expenses

        scenario_results.append({
            "Scenario": scenario_name,
            "Sector": sector["Sector"],
            "Scenario_Revenue": new_revenue,
            "Scenario_Expenses": new_expenses,
            "Scenario_Balance": new_balance
        })

scenario_comparison = pd.DataFrame(scenario_results)

print("ATHAR AI - MULTI-SCENARIO ANALYSIS")

display(
    scenario_comparison.groupby("Scenario")[
        ["Scenario_Revenue", "Scenario_Expenses", "Scenario_Balance"]
    ].sum().round(2)
)

print("\nTotal scenario records:", len(scenario_comparison))



# Level 7 - Scenario Engine Testing

print("ATHAR AI - SCENARIO ENGINE TESTS")

# Test 1: Expected number of records
assert len(scenario_comparison) == len(athar_data) * 4
print("PASS - Scenario record count")

# Test 2: Baseline must match original financial data
baseline = scenario_comparison[
    scenario_comparison["Scenario"] == "Baseline"
].set_index("Sector")

original = athar_data.set_index("Sector")

assert np.allclose(
    baseline.loc[original.index, "Scenario_Balance"],
    original["Balance"]
)
print("PASS - Baseline consistency")

# Test 3: Revenue decrease should reduce total balance
baseline_total = baseline["Scenario_Balance"].sum()

revenue_drop_total = scenario_comparison[
    scenario_comparison["Scenario"] == "Revenue -10%"
]["Scenario_Balance"].sum()

assert revenue_drop_total < baseline_total
print("PASS - Revenue decrease impact")

# Test 4: Financial identity must hold
assert np.allclose(
    scenario_comparison["Scenario_Revenue"]
    - scenario_comparison["Scenario_Expenses"],
    scenario_comparison["Scenario_Balance"]
)
print("PASS - Financial calculations")

print("\nALL SCENARIO TESTS PASSED!")

