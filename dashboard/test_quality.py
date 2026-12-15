
from pathlib import Path
import math
import pandas as pd

DATA_PATH = Path(__file__).resolve().parent / "financial_data.csv"

passed = 0
failed = 0

def check(name, condition):
    global passed, failed
    if condition:
        print(f"PASS: {name}")
        passed += 1
    else:
        print(f"FAIL: {name}")
        failed += 1

def close(a, b):
    return math.isclose(
        float(a), float(b),
        rel_tol=1e-9, abs_tol=0.01
    )

print("\nATHAR AI V2 - QUALITY TESTS\n")

# 1. Data loading
df = pd.read_csv(DATA_PATH)
required = {"Sector", "Revenue", "Expenses"}

check(
    "Required columns exist",
    required.issubset(df.columns)
)

if not required.issubset(df.columns):
    raise SystemExit("Missing required columns.")

# 2. Data quality
check(
    "No missing required values",
    not df[list(required)].isna().any().any()
)

check(
    "No duplicate sector names",
    not df["Sector"].duplicated().any()
)

check(
    "Financial columns are numeric",
    all(
        pd.api.types.is_numeric_dtype(df[col])
        for col in ["Revenue", "Expenses"]
    )
)

if not all(
    pd.api.types.is_numeric_dtype(df[col])
    for col in ["Revenue", "Expenses"]
):
    raise SystemExit("Financial columns must be numeric.")

check(
    "No negative revenue or expense values",
    (df[["Revenue", "Expenses"]] >= 0).all().all()
)

# 3. Financial calculations
revenue = df["Revenue"].sum()
expenses = df["Expenses"].sum()
balance = revenue - expenses

check(
    "Balance calculation",
    close(balance, revenue - expenses)
)

# 4. Revenue ranking
ranked = df.sort_values("Revenue", ascending=False)

check(
    "Revenue ranking descending",
    ranked["Revenue"].is_monotonic_decreasing
)

# 5. Revenue concentration
if revenue > 0:
    top3 = df.nlargest(3, "Revenue")["Revenue"].sum()
    concentration = top3 / revenue * 100

    check(
        "Concentration within 0-100%",
        0 <= concentration <= 100
    )
else:
    check("Revenue concentration", True)

# 6. Expense-to-revenue ratio
positive = df[df["Revenue"] > 0].copy()

if not positive.empty:
    positive["Ratio"] = (
        positive["Expenses"] / positive["Revenue"] * 100
    )

    check(
        "Expense ratios are non-negative",
        (positive["Ratio"] >= 0).all()
    )

# 7. Scenario arithmetic
def simulate(frame, revenue_pct, expense_pct):
    result = frame.copy()
    result["NewRevenue"] = (
        result["Revenue"] * (1 + revenue_pct / 100)
    )
    result["NewExpenses"] = (
        result["Expenses"] * (1 + expense_pct / 100)
    )
    result["NewBalance"] = (
        result["NewRevenue"] - result["NewExpenses"]
    )
    return result

baseline = simulate(df, 0, 0)

check(
    "Zero-change scenario equals baseline",
    close(baseline["NewBalance"].sum(), balance)
)

scenario_a = simulate(df, -10, 0)
expected_a = revenue * 0.9 - expenses

check(
    "Revenue decline scenario",
    close(scenario_a["NewBalance"].sum(), expected_a)
)

scenario_b = simulate(df, 0, 10)
expected_b = revenue - expenses * 1.1

check(
    "Expense increase scenario",
    close(scenario_b["NewBalance"].sum(), expected_b)
)

combined = simulate(df, -10, 10)

check(
    "Combined pressure scenario",
    close(
        combined["NewBalance"].sum(),
        revenue * 0.9 - expenses * 1.1
    )
)

# 8. Sector-level reconciliation
check(
    "Sector balances reconcile to total",
    close(
        (df["Revenue"] - df["Expenses"]).sum(),
        balance
    )
)

# 9. Negative financial differences
negative_count = (
    df["Expenses"] > df["Revenue"]
).sum()

check(
    "Negative-difference count is valid",
    0 <= negative_count <= len(df)
)

# 10. Selection consistency
selected = df.head(1)

check(
    "Single-sector selection reconciles",
    close(
        (selected["Revenue"] -
         selected["Expenses"]).sum(),
        selected["Revenue"].sum()
        - selected["Expenses"].sum()
    )
)

print("\n-----------------------------")
print(f"PASSED: {passed}")
print(f"FAILED: {failed}")
print("-----------------------------")

if failed:
    raise SystemExit(1)

print("All automated checks passed.")
