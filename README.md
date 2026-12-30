# Business Controller Dashboard

How do changes in sales, margins and working capital explain Target's operating cash flow?

## About Target

Target Corporation is a U.S. retailer selling everyday essentials and general merchandise through stores and digital channels. It reports one operating segment. The holiday season concentrates sales in Q4, so the dashboard compares matching fiscal periods. [Target FY2025 annual report](https://www.sec.gov/Archives/edgar/data/27419/000002741926000016/tgt-20260131.htm)

This project uses [Target Corporation's SEC filings](https://www.sec.gov/edgar/browse/?CIK=27419) from FY2024 through FY2026 Q3. Financial amounts are in USD millions.

## Getting started

Open the project folder in VS Code with the Python and Jupyter extensions installed.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Launch the Executive Overview with the included dashboard data.

```bash
python -m streamlit run dashboard/app.py
```

The default view compares the first nine months of FY2026 with FY2025. Select Q4 or Full year for FY2026 to compare the base, upside and downside forecasts. Full-year estimates combine reported results through Q3 with the selected Q4 scenario. Operating margin changes are in percentage points. Free cash flow equals operating cash flow less capital spending.

## Rebuild the dashboard data

1. Run [Notebook 01](notebooks/01_sec_filings.ipynb) and [Notebook 02](notebooks/02_data_quality.ipynb) in order. The [source CSV](data/source/target_filings.csv) contains the filing links and transcribed figures.
2. From the project root, run `python -m src.prepare_dashboard`. The script checks the audit fingerprint and exports both dashboard tables.
3. Run [Notebook 03](notebooks/03_financial_analysis.ipynb) for the two complete fiscal years and [Notebook 04](notebooks/04_baseline_forecast.ipynb) for the forecast test and FY2026 scenarios.

The [actuals table](data/dashboard/target_performance.csv) contains 11 quarters and two annual totals. Quarter 0 represents a complete fiscal year. Use either the annual row or the quarterly rows to avoid double counting.

The [scenario table](data/dashboard/target_q4_scenarios.csv) contains three alternative Q4 forecasts. Columns prefixed with `fy2026_` already include the first nine months. Select one scenario at a time.

Git ignores local downloads and intermediate audit files under data/raw and data/processed.
