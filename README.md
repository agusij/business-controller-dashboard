# Business Controller Dashboard

How do changes in sales, margins and working capital explain Target's operating cash flow?

This project uses [Target Corporation's SEC filings](https://www.sec.gov/edgar/browse/?CIK=27419) for fiscal years 2024 and 2025. The analysis will compare eight quarters in USD.

## Getting started

Open the project folder in VS Code with the Python and Jupyter extensions installed.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Open [Notebook 01](notebooks/01_sec_filings.ipynb) and select the project's .venv kernel. The first exercise checks the source and fiscal dates offline.

## Project plan

1. Inspect the [SEC Company Facts endpoint](https://data.sec.gov/api/xbrl/companyfacts/CIK0000027419.json) and identify the original 10-Q and 10-K filings.
2. Audit units, periods, duplicate disclosures and amendments. Reconcile results against the statements.
3. Derive quarterly cash flow from cumulative figures and compare matching quarters across years.
4. Build Streamlit views for executive performance, profitability and cash flow.

Keep source snapshots in data/raw and derived tables in data/processed. Git ignores both. Shared transformations will live in src, validation checks in tests and the app in dashboard.
