
from pathlib import Path
import streamlit as st
import pandas as pd
from datetime import datetime, timezone
from html import escape

st.set_page_config(
    page_title="Athar AI V2 | Funding Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- DATA ----------
@st.cache_data
def load_data():
    file_path = Path(__file__).resolve().parent / "financial_data.csv"
    df = pd.read_csv(file_path)

    required = {"Sector", "Revenue", "Expenses"}
    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df["Revenue"] = pd.to_numeric(df["Revenue"], errors="raise")
    df["Expenses"] = pd.to_numeric(df["Expenses"], errors="raise")
    df["Sector"] = df["Sector"].astype(str)

    return df

data = load_data()

# ---------- STYLE ----------
st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
h1, h2, h3 {
    letter-spacing: -0.4px;
}
[data-testid="stMetric"] {
    background: #10283b;
    border: 1px solid #28516a;
    border-radius: 12px;
    padding: 16px;
}
[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #ffffff;
}
</style>
""", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
with st.sidebar:
    st.title("Athar AI V2")
    st.caption("Funding Intelligence Platform")
    st.divider()

    selected_sectors = st.multiselect(
        "Select sectors",
        options=sorted(data["Sector"].unique()),
        default=sorted(data["Sector"].unique())
    )

    st.divider()
    st.info("Dataset: 2024 | Saudi Arabia")
    st.caption("Descriptive financial analysis")

if not selected_sectors:
    st.warning("Please select at least one sector.")
    st.stop()

filtered = data[data["Sector"].isin(selected_sectors)].copy()

filtered["Balance"] = filtered["Revenue"] - filtered["Expenses"]

filtered["Expense_Ratio"] = (
    filtered["Expenses"]
    / filtered["Revenue"].where(filtered["Revenue"] != 0)
    * 100
)

# ---------- HEADER ----------
st.title("Athar AI — Funding Intelligence")
st.subheader("Financial Intelligence for Saudi Nonprofit Sectors")

st.caption(
    "2024 Financial Data | SAR | "
    f"{filtered['Sector'].nunique()} selected sectors"
)

st.divider()

# ---------- KPI ----------
total_revenue = filtered["Revenue"].sum()
total_expenses = filtered["Expenses"].sum()
total_balance = total_revenue - total_expenses

expense_ratio = (
    total_expenses / total_revenue * 100
    if total_revenue != 0 else None
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"{total_revenue / 1e9:,.2f} B SAR")
col2.metric("Total Expenses", f"{total_expenses / 1e9:,.2f} B SAR")
col3.metric("Financial Difference", f"{total_balance / 1e9:,.2f} B SAR")
col4.metric(
    "Expense / Revenue",
    f"{expense_ratio:,.1f}%" if expense_ratio is not None else "N/A"
)

st.divider()

# ---------- TABS ----------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Financial Overview",
    "Sector Analysis",
    "Scenario Simulator",
    "Financial Insights",
    "Export Reports"
])



with tab1:
    st.header("Financial Overview")

    chart_data = filtered.set_index("Sector")[
        ["Revenue", "Expenses"]
    ] / 1e9

    st.bar_chart(chart_data)

    st.subheader("Financial Data")

    st.dataframe(
        filtered,
        width="stretch",
        hide_index=True
    )

    st.info(
        "Financial differences are descriptive indicators, "
        "not direct measurements of funding needs."
    )


with tab2:
    st.header("Sector Intelligence")
    st.write("Advanced financial analysis and sector comparison.")

    # 1. Rankings
    st.subheader("1. Financial Rankings")

    ranking_type = st.radio(
        "Rank sectors by:",
        ["Revenue", "Expenses", "Balance"],
        horizontal=True
    )

    ranked = filtered.sort_values(
        ranking_type, ascending=False
    )

    st.bar_chart(
        ranked.set_index("Sector")[[ranking_type]] / 1e9
    )

    st.dataframe(
        ranked[["Sector", "Revenue", "Expenses", "Balance"]],
        hide_index=True,
        width="stretch"
    )

    st.divider()

    # 2. Sector comparison
    st.subheader("2. Compare Two Sectors")

    sectors = sorted(filtered["Sector"].unique())

    if len(sectors) >= 2:
        sector_a = st.selectbox(
            "First sector", sectors, index=0
        )
        sector_b = st.selectbox(
            "Second sector", sectors, index=1
        )

        if sector_a == sector_b:
            st.warning("Please select two different sectors.")
        else:
            comparison = filtered[
                filtered["Sector"].isin([sector_a, sector_b])
            ].copy()

            comparison["Expense Ratio (%)"] = (
                comparison["Expenses"]
                / comparison["Revenue"].replace(0, float("nan"))
                * 100
            )

            st.dataframe(
                comparison[
                    [
                        "Sector", "Revenue", "Expenses",
                        "Balance", "Expense Ratio (%)"
                    ]
                ],
                hide_index=True,
                width="stretch"
            )

            st.bar_chart(
                comparison.set_index("Sector")[
                    ["Revenue", "Expenses"]
                ] / 1e9
            )
    else:
        st.info("Select at least two sectors in the sidebar.")

    st.divider()

    # 3. Revenue concentration
    st.subheader("3. Revenue Concentration")

    top_three = filtered.nlargest(3, "Revenue")
    selected_total = filtered["Revenue"].sum()

    concentration = (
        top_three["Revenue"].sum() / selected_total * 100
        if selected_total > 0 else None
    )

    st.metric(
        "Top 3 Revenue Share",
        f"{concentration:.1f}%"
        if concentration is not None else "N/A"
    )

    st.caption(
        "This indicator measures the revenue share of "
        "the three largest sectors within the current selection."
    )

    st.divider()

    # 4. Financial indicators
    st.subheader("4. Financial Indicators")

    indicators = filtered.copy()

    indicators["Expense Ratio (%)"] = (
        indicators["Expenses"]
        / indicators["Revenue"].replace(0, float("nan"))
        * 100
    )

    indicators["Expenses Above Revenue"] = (
        indicators["Expenses"] > indicators["Revenue"]
    )

    negative_count = int(
        indicators["Expenses Above Revenue"].sum()
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Sectors with Expenses Above Revenue",
        negative_count
    )

    c2.metric(
        "Sectors Analyzed",
        len(indicators)
    )

    st.dataframe(
        indicators[
            [
                "Sector",
                "Balance",
                "Expense Ratio (%)",
                "Expenses Above Revenue"
            ]
        ],
        hide_index=True,
        width="stretch"
    )

    if negative_count:
        st.warning(
            f"{negative_count} selected sector(s) have "
            "expenses above reported revenues."
        )
    else:
        st.success(
            "No selected sectors have expenses above "
            "reported revenues."
        )

    st.info(
        "These indicators describe reported financial "
        "patterns. They do not establish financial risk "
        "levels or determine funding needs."
    )



with tab3:
    st.header("What-If Simulator 2.0")
    st.write(
        "Create and compare hypothetical financial scenarios "
        "using the selected 2024 nonprofit sectors."
    )

    presets = {
        "No Change": (0, 0),
        "Revenue Decline": (-10, 0),
        "Expense Increase": (0, 10),
        "Combined Pressure": (-10, 10),
        "Revenue Growth": (10, 0),
        "Efficiency Scenario": (0, -10),
        "Custom": None
    }

    def scenario_controls(name, key):
        st.subheader(name)

        preset = st.selectbox(
            "Choose scenario",
            list(presets.keys()),
            key=f"{key}_preset"
        )

        if preset == "Custom":
            revenue_pct = st.slider(
                "Revenue change (%)",
                -50, 50, 0, 5,
                key=f"{key}_revenue"
            )
            expense_pct = st.slider(
                "Expense change (%)",
                -50, 50, 0, 5,
                key=f"{key}_expense"
            )
        else:
            revenue_pct, expense_pct = presets[preset]
            st.caption(
                f"Revenue: {revenue_pct:+}% | "
                f"Expenses: {expense_pct:+}%"
            )

        return revenue_pct, expense_pct

    def calculate_scenario(df, revenue_pct, expense_pct):
        result = df.copy()

        result["Scenario_Revenue"] = (
            result["Revenue"] * (1 + revenue_pct / 100)
        )

        result["Scenario_Expenses"] = (
            result["Expenses"] * (1 + expense_pct / 100)
        )

        result["Scenario_Balance"] = (
            result["Scenario_Revenue"]
            - result["Scenario_Expenses"]
        )

        return result

    st.divider()

    # Scenario inputs
    col_a, col_b = st.columns(2)

    with col_a:
        revenue_a, expense_a = scenario_controls(
            "Scenario A", "scenario_a"
        )

    with col_b:
        revenue_b, expense_b = scenario_controls(
            "Scenario B", "scenario_b"
        )

    scenario_a = calculate_scenario(
        filtered, revenue_a, expense_a
    )

    scenario_b = calculate_scenario(
        filtered, revenue_b, expense_b
    )

    baseline_revenue = filtered["Revenue"].sum()
    baseline_expenses = filtered["Expenses"].sum()
    baseline_balance = baseline_revenue - baseline_expenses

    a_revenue = scenario_a["Scenario_Revenue"].sum()
    a_expenses = scenario_a["Scenario_Expenses"].sum()
    a_balance = scenario_a["Scenario_Balance"].sum()

    b_revenue = scenario_b["Scenario_Revenue"].sum()
    b_expenses = scenario_b["Scenario_Expenses"].sum()
    b_balance = scenario_b["Scenario_Balance"].sum()

    st.divider()
    st.subheader("Financial Scenario Comparison")

    baseline_col, a_col, b_col = st.columns(3)

    baseline_col.metric(
        "Baseline Balance",
        f"{baseline_balance / 1e9:,.2f} B SAR"
    )

    a_col.metric(
        "Scenario A Balance",
        f"{a_balance / 1e9:,.2f} B SAR",
        delta=f"{(a_balance - baseline_balance) / 1e9:+,.2f} B"
    )

    b_col.metric(
        "Scenario B Balance",
        f"{b_balance / 1e9:,.2f} B SAR",
        delta=f"{(b_balance - baseline_balance) / 1e9:+,.2f} B"
    )

    comparison = pd.DataFrame({
        "Scenario": ["Baseline", "Scenario A", "Scenario B"],
        "Revenue": [
            baseline_revenue, a_revenue, b_revenue
        ],
        "Expenses": [
            baseline_expenses, a_expenses, b_expenses
        ],
        "Balance": [
            baseline_balance, a_balance, b_balance
        ]
    })

    st.subheader("Overall Financial Comparison")

    st.dataframe(
        comparison,
        width="stretch",
        hide_index=True
    )

    st.bar_chart(
        comparison.set_index("Scenario")[
            ["Revenue", "Expenses", "Balance"]
        ] / 1e9
    )

    st.divider()
    st.subheader("Sector-Level Impact")

    sector_impact = filtered[
        ["Sector", "Revenue", "Expenses"]
    ].copy()

    sector_impact["Baseline_Balance"] = (
        sector_impact["Revenue"]
        - sector_impact["Expenses"]
    )

    sector_impact["Scenario_A_Balance"] = (
        scenario_a["Scenario_Balance"].to_numpy()
    )

    sector_impact["Scenario_B_Balance"] = (
        scenario_b["Scenario_Balance"].to_numpy()
    )

    sector_impact["A_Change"] = (
        sector_impact["Scenario_A_Balance"]
        - sector_impact["Baseline_Balance"]
    )

    sector_impact["B_Change"] = (
        sector_impact["Scenario_B_Balance"]
        - sector_impact["Baseline_Balance"]
    )

    st.dataframe(
        sector_impact[
            [
                "Sector",
                "Baseline_Balance",
                "Scenario_A_Balance",
                "Scenario_B_Balance",
                "A_Change",
                "B_Change"
            ]
        ],
        hide_index=True,
        width="stretch"
    )

    st.subheader("Balance Comparison by Sector")

    st.bar_chart(
        sector_impact.set_index("Sector")[
            [
                "Baseline_Balance",
                "Scenario_A_Balance",
                "Scenario_B_Balance"
            ]
        ] / 1e9
    )

    st.divider()
    st.info(
        "All scenarios apply hypothetical percentage changes "
        "to reported 2024 financial figures. "
        "They are not forecasts, predictions, or funding "
        "allocation recommendations."
    )


# ---------- FINANCIAL INSIGHTS ----------
with tab4:
    st.header("Financial Insights Engine")
    st.write(
        "Automatically generated, explainable insights "
        "based on reported 2024 financial data."
    )

    insights_data = filtered.copy()

    insights_data["Financial_Difference"] = (
        insights_data["Revenue"] - insights_data["Expenses"]
    )

    insights_data["Expense_Ratio"] = (
        insights_data["Expenses"]
        / insights_data["Revenue"].replace(0, float("nan"))
        * 100
    )

    revenue_total = insights_data["Revenue"].sum()
    expense_total = insights_data["Expenses"].sum()
    financial_difference = revenue_total - expense_total

    sector_count = insights_data["Sector"].nunique()

    st.divider()

    # 1. Executive summary
    st.subheader("1. Executive Financial Summary")

    st.info(
        f"The selected {sector_count} sector(s) reported "
        f"total revenues of {revenue_total / 1e9:,.2f} "
        f"billion SAR and total expenses of "
        f"{expense_total / 1e9:,.2f} billion SAR in 2024. "
        f"The aggregate revenue-expense difference was "
        f"{financial_difference / 1e9:,.2f} billion SAR."
    )

    # 2. Highest revenue sector
    st.subheader("2. Revenue Leadership")

    if not insights_data.empty:
        top_sector = insights_data.loc[
            insights_data["Revenue"].idxmax()
        ]

        st.success(
            f"The highest-revenue sector in the current "
            f"selection is {top_sector['Sector']}, "
            f"with reported revenue of "
            f"{top_sector['Revenue'] / 1e9:,.2f} "
            f"billion SAR."
        )

    # 3. Revenue concentration
    st.subheader("3. Revenue Concentration Insight")

    if revenue_total > 0:
        top_three_revenue = (
            insights_data.nlargest(3, "Revenue")["Revenue"].sum()
        )

        concentration_pct = (
            top_three_revenue / revenue_total * 100
        )

        st.metric(
            "Top 3 Revenue Concentration",
            f"{concentration_pct:.1f}%"
        )

        if sector_count >= 4:
            if concentration_pct >= 70:
                st.warning(
                    "At least 70% of selected-sector revenue "
                    "is concentrated in the three largest "
                    "sectors. This indicates high revenue "
                    "concentration within the selection."
                )
            elif concentration_pct >= 50:
                st.info(
                    "Between 50% and 70% of selected-sector "
                    "revenue is concentrated in the three "
                    "largest sectors."
                )
            else:
                st.success(
                    "The three largest sectors account for "
                    "less than 50% of selected-sector revenue."
                )
        else:
            st.caption(
                "The current selection contains three or "
                "fewer sectors, so the top-three share is "
                "not useful for concentration classification."
            )
    else:
        st.info(
            "Revenue concentration cannot be calculated "
            "because total selected revenue is not positive."
        )

    st.caption(
        "Concentration thresholds are descriptive rules "
        "used for this dashboard, not official benchmarks."
    )

    # 4. Expense ratio analysis
    st.subheader("4. Expense-to-Revenue Insights")

    valid_ratios = insights_data[
        insights_data["Revenue"] > 0
    ].copy()

    if not valid_ratios.empty:
        highest_ratio = valid_ratios.loc[
            valid_ratios["Expense_Ratio"].idxmax()
        ]

        st.info(
            f"The highest expense-to-revenue ratio "
            f"among sectors with positive revenue is "
            f"{highest_ratio['Sector']} "
            f"({highest_ratio['Expense_Ratio']:.1f}%)."
        )

    zero_revenue = insights_data[
        insights_data["Revenue"] == 0
    ]

    if not zero_revenue.empty:
        st.warning(
            f"{len(zero_revenue)} sector(s) have zero "
            "reported revenue. Their expense-to-revenue "
            "ratios are undefined."
        )

    # 5. Financial alerts
    st.subheader("5. Financial Alerts")

    above_revenue = insights_data[
        insights_data["Expenses"] > insights_data["Revenue"]
    ]

    if not above_revenue.empty:
        st.warning(
            f"{len(above_revenue)} sector(s) reported "
            "expenses above revenues."
        )

        st.dataframe(
            above_revenue[
                [
                    "Sector",
                    "Revenue",
                    "Expenses",
                    "Financial_Difference"
                ]
            ],
            hide_index=True,
            width="stretch"
        )
    else:
        st.success(
            "No selected sectors reported expenses "
            "above revenues."
        )

    # 6. Scenario interpretation
    st.subheader("6. Scenario Interpretation")

    def explain_scenario(label, scenario_balance):
        change = scenario_balance - financial_difference

        if abs(change) < 0.01:
            return (
                f"{label}: The aggregate financial "
                "difference remains unchanged."
            )

        direction = (
            "increases" if change > 0 else "decreases"
        )

        return (
            f"{label}: The aggregate revenue-expense "
            f"difference {direction} by "
            f"{abs(change) / 1e9:,.2f} billion SAR "
            "relative to the 2024 baseline."
        )

    st.write(explain_scenario("Scenario A", a_balance))
    st.write(explain_scenario("Scenario B", b_balance))

    # 7. Responsible interpretation
    st.divider()

    st.warning(
        "These insights are generated using transparent "
        "calculation rules and 2024 sector-level data. "
        "They do not represent machine-learning "
        "predictions, verified financial risk ratings, "
        "or direct estimates of funding needs."
    )


# ---------- EXPORT REPORTS ----------
with tab5:
    st.header("Export Reports")
    st.write(
        "Download financial analysis, scenario results, "
        "and an explainable executive report."
    )

    report_date = datetime.now(timezone.utc).strftime(
        "%Y-%m-%d %H:%M UTC"
    )

    st.caption(
        f"Financial data year: 2024 | "
        f"Report generated: {report_date}"
    )

    # 1. Financial data export
    st.subheader("1. Financial Data Export")

    financial_export = filtered[
        ["Sector", "Revenue", "Expenses", "Balance"]
    ].copy()

    financial_export["Expense_Ratio_Pct"] = (
        financial_export["Expenses"]
        / financial_export["Revenue"].replace(0, float("nan"))
        * 100
    )

    st.download_button(
        label="Download Financial Data (CSV)",
        data=financial_export.to_csv(index=False).encode("utf-8-sig"),
        file_name="athar_financial_data_2024.csv",
        mime="text/csv",
        key="download_financial"
    )

    st.divider()

    # 2. Scenario comparison export
    st.subheader("2. Scenario Comparison Export")

    st.download_button(
        label="Download Scenario Comparison (CSV)",
        data=comparison.to_csv(index=False).encode("utf-8-sig"),
        file_name="athar_scenario_comparison.csv",
        mime="text/csv",
        key="download_comparison"
    )

    st.divider()

    # 3. Sector impact export
    st.subheader("3. Sector Impact Export")

    st.download_button(
        label="Download Sector Impact (CSV)",
        data=sector_impact.to_csv(index=False).encode("utf-8-sig"),
        file_name="athar_sector_impact.csv",
        mime="text/csv",
        key="download_impact"
    )

    st.divider()

    # 4. Executive report
    st.subheader("4. Executive Financial Report")

    selected_names = ", ".join(
        str(name) for name in sorted(filtered["Sector"].unique())
    )

    baseline_balance = total_revenue - total_expenses

    negative_sectors = filtered[
        filtered["Expenses"] > filtered["Revenue"]
    ]

    concentration_value = (
        filtered.nlargest(3, "Revenue")["Revenue"].sum()
        / total_revenue * 100
        if total_revenue > 0 else None
    )

    def fmt_sar(value):
        return f"{value:,.2f} SAR"

    report_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Athar AI V2 Executive Report</title>
<style>
body {{
    font-family: Arial, sans-serif;
    max-width: 900px;
    margin: 40px auto;
    padding: 20px;
    color: #17324a;
    line-height: 1.6;
}}
h1, h2 {{ color: #123d59; }}
table {{
    border-collapse: collapse;
    width: 100%;
    margin: 15px 0;
}}
th, td {{
    border: 1px solid #d5dfe5;
    padding: 10px;
    text-align: left;
}}
th {{ background: #edf3f6; }}
.note {{
    background: #f3f6f8;
    padding: 14px;
    border-left: 4px solid #247a92;
}}
@media print {{
    body {{ margin: 0; }}
}}
</style>
</head>
<body>
<h1>Athar AI V2 — Executive Financial Report</h1>
<p><strong>Financial data:</strong> 2024</p>
<p><strong>Generated:</strong> {report_date}</p>
<p><strong>Selected sectors:</strong> {escape(selected_names)}</p>

<h2>1. Financial Overview</h2>
<table>
<tr><th>Indicator</th><th>Value</th></tr>
<tr><td>Total Revenue</td><td>{fmt_sar(total_revenue)}</td></tr>
<tr><td>Total Expenses</td><td>{fmt_sar(total_expenses)}</td></tr>
<tr><td>Revenue - Expenses</td><td>{fmt_sar(baseline_balance)}</td></tr>
<tr><td>Selected Sectors</td><td>{filtered['Sector'].nunique()}</td></tr>
</table>

<h2>2. Sector Intelligence</h2>
<p>Top-three revenue share:
<strong>{f'{concentration_value:.1f}%' if concentration_value is not None else 'N/A'}</strong>
of selected-sector revenues.</p>
<p>Sectors with expenses above revenues:
<strong>{len(negative_sectors)}</strong>.</p>

<h2>3. Scenario Comparison</h2>
<table>
<tr><th>Scenario</th><th>Revenue</th><th>Expenses</th><th>Difference</th></tr>
<tr><td>Baseline</td><td>{fmt_sar(total_revenue)}</td><td>{fmt_sar(total_expenses)}</td><td>{fmt_sar(baseline_balance)}</td></tr>
<tr><td>Scenario A ({revenue_a:+}% revenue, {expense_a:+}% expenses)</td><td>{fmt_sar(a_revenue)}</td><td>{fmt_sar(a_expenses)}</td><td>{fmt_sar(a_balance)}</td></tr>
<tr><td>Scenario B ({revenue_b:+}% revenue, {expense_b:+}% expenses)</td><td>{fmt_sar(b_revenue)}</td><td>{fmt_sar(b_expenses)}</td><td>{fmt_sar(b_balance)}</td></tr>
</table>

<h2>4. Interpretation</h2>
<p>The financial figures summarize the selected
2024 Saudi nonprofit sectors. Scenario values
represent arithmetic adjustments to those figures.</p>

<div class="note">
<strong>Methodology and limitations:</strong>
This report uses sector-level aggregated data.
It does not establish organization-level financial
conditions, funding needs, verified risk ratings,
or machine-learning forecasts. The scenario
results are hypothetical, not predictions.
</div>

<p><small>Generated by Athar AI V2 —
Explainable Financial Intelligence.</small></p>
</body>
</html>"""

    st.download_button(
        label="Download Executive Report (HTML)",
        data=report_html.encode("utf-8"),
        file_name="athar_executive_report.html",
        mime="text/html",
        key="download_report"
    )

    st.info(
        "Open the downloaded HTML report in a browser. "
        "Use Ctrl+P and select Save as PDF to create a PDF copy."
    )

    st.divider()
    st.caption(
        "Exports reflect the currently selected sectors "
        "and scenario settings. Data source year: 2024."
    )

st.divider()
st.caption(
    "Athar AI V2 | Explainable Financial Intelligence | "
    "2024 Dataset"
)
