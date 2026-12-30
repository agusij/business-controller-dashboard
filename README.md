# Business Controller Dashboard

How do changes in sales, margins and working capital explain Target's operating cash flow?

This project uses [Target Corporation's SEC filings](https://www.sec.gov/edgar/browse/?CIK=27419) from FY2024 through FY2026 Q3. Financial amounts are in USD millions.

## Getting started

Open the project folder in VS Code with the Python and Jupyter extensions installed.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Open [Notebook 01](notebooks/01_sec_filings.ipynb) and select the project's .venv kernel. The first exercise checks the source and fiscal dates offline.

## Rebuild the dashboard data

1. Run [Notebook 01](notebooks/01_sec_filings.ipynb) and [Notebook 02](notebooks/02_data_quality.ipynb) in order. The [source CSV](data/source/target_filings.csv) contains the filing links and transcribed figures.
2. From the project root, run `python -m src.prepare_dashboard`. The script checks the audit fingerprint and exports both dashboard tables.
3. Run [Notebook 03](notebooks/03_financial_analysis.ipynb) for the two complete fiscal years and [Notebook 04](notebooks/04_baseline_forecast.ipynb) for the forecast test and FY2026 scenarios.

The [actuals table](data/dashboard/target_performance.csv) contains 11 quarters and two annual totals. Quarter 0 represents a complete fiscal year. Use either the annual row or the quarterly rows to avoid double counting.

The [scenario table](data/dashboard/target_q4_scenarios.csv) contains three alternative Q4 forecasts. Columns prefixed with `fy2026_` already include the first nine months. Select one scenario at a time.

Git ignores local downloads and intermediate audit files under data/raw and data/processed.
