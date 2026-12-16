# Athar AI V2 — Funding Intelligence

An interactive financial analytics and decision-support platform for the Saudi nonprofit sector.

Developed for the Data Analytics Hackathon 2 (2026).

## Overview

Athar AI V2 transforms sector-level financial data into actionable analytical insights through interactive dashboards, financial comparisons, and scenario simulations.

The platform supports evidence-informed financial review and planning without automating funding decisions.

## Key Features

- Interactive financial dashboard with sector filtering.
- Revenue and expense analysis.
- Sector ranking and comparative analysis.
- Revenue concentration analysis.
- Expense-to-revenue indicators.
- What-if scenario simulation.
- Baseline and scenario comparison.
- Rule-based financial insights.
- CSV exports and executive report generation.
- Automated data quality and calculation tests.

## Key Findings

The analysis covers 11 Saudi nonprofit sectors using 2024 financial data.

| Indicator | Result |
|---|---:|
| Total Revenue | SAR 73.12B |
| Total Expenses | SAR 60.79B |
| Revenue-Expense Difference | SAR 12.32B |
| Top 3 Sectors' Revenue Share | 72.3% |
| Sectors with Negative Financial Difference | 1 |

These findings are descriptive indicators, not funding recommendations or financial forecasts.

## Technology Stack

- Python
- Pandas
- NumPy
- Streamlit
- Matplotlib
- Plotly
- OpenPyXL
- Jupyter Notebook
- Google Colab

## System Workflow

Financial Data → Data Processing → Financial Analysis → Interactive Dashboard → Scenario Simulation → Insights and Reports

## Project Demo

[Watch the project demonstration](https://drive.google.com/file/d/1RQvnRK6JQwSe2uUkh3CSBq4q8-qE6-rh/view?usp=sharing)

## Getting Started

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Launch the dashboard from the project root:

```bash
python -m streamlit run dashboard/app.py
```

Open the application at:

http://localhost:8501

The dashboard requires a compatible financial CSV file at `dashboard/financial_data.csv`.

## Quality Assurance

Run the automated quality tests:

```bash
python dashboard/test_quality.py
```

Latest local test results:

- Passed: 16
- Failed: 0

The tests cover data integrity, financial calculations, scenario logic, and reconciliation of sector-level results.

## Data Source

## Data Source

- Publisher: General Authority for Statistics (GASTAT), Saudi Arabia.
- Dataset: Non-profit Organizations Statistics 2024.
- Source tables: Table 4 (Total Revenues) and Table 5 (Total Expenditures).
- Coverage: 11 nonprofit sectors.
- Currency: Saudi Riyal (SAR).

Official publication:
https://www.stats.gov.sa/documents/d/guest/npo-2024-ar-pdf

Data reuse policy:
https://www.stats.gov.sa/en/use-policy

The original data was cleaned, processed, and analyzed using Python. Financial indicators, visualizations, and scenario simulations are independently derived by the project author.

Athar AI V2 is an independent project and is not affiliated with or endorsed by GASTAT.

The original Excel workbook is not redistributed in this repository.


## Responsible AI and Limitations

- The current implementation uses deterministic calculations and rule-based insights.
- No trained machine-learning prediction model is included.
- ChatGPT assisted with development and documentation.
- Scenario simulations are hypothetical, not forecasts.
- Financial differences do not directly measure funding needs.
- The analysis covers a single reporting year.
- Financial indicators should not be used alone to allocate funding.

## Future Improvements

- Multi-year financial analysis.
- Integration of beneficiary and social impact indicators.
- Automated data ingestion.
- Advanced forecasting when sufficient historical data becomes available.

## Project Status

Completed analytical prototype developed for the Data Analytics Hackathon 2.

## Author

Dana Almutairi

Software Engineering | Data Analytics | AI

## Application Screenshots

### Financial Dashboard
![Dashboard](assets/dashboard.png)

### Sector Intelligence
![Sector Intelligence](assets/sector_intelligence.png)

### What-If Simulator
![Scenario Simulator](assets/scenario_simulator.png)

### Financial Insights
![Financial Insights](assets/financial_insights.png)
