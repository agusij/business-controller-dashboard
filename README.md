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

## Deploy on Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) and connect GitHub. Give Streamlit access to the repository.
2. Select **Create app** and choose the option to deploy from GitHub. Use repository `agusij/business-controller-dashboard`, branch `main` and main file path `dashboard/app.py`.
3. In **Advanced settings**, choose Python 3.11 and leave Secrets empty. Save and deploy. Streamlit installs the root `requirements.txt` and reads the two committed CSVs in `data/dashboard/`.
4. Check the app's sharing settings before distributing the URL. Open Executive overview and verify that FY2026 first nine months shows $79,049m in net sales. Select Q4 and confirm that the result is labeled as a forecast.

## Rebuild the dashboard data

1. Run [Notebook 01](notebooks/01_sec_filings.ipynb) and [Notebook 02](notebooks/02_data_quality.ipynb) in order. The [source CSV](data/source/target_filings.csv) contains the filing links and transcribed figures.
2. From the project root, run `python -m src.prepare_dashboard`. The script checks the audit fingerprint and exports both dashboard tables.
3. Run [Notebook 03](notebooks/03_financial_analysis.ipynb) for the two complete fiscal years and [Notebook 04](notebooks/04_baseline_forecast.ipynb) for the forecast test and FY2026 scenarios.

The [actuals table](data/dashboard/target_performance.csv) contains 11 quarters and two annual totals. Quarter 0 represents a complete fiscal year. Use either the annual row or the quarterly rows to avoid double counting.

### Refresh after a new filing

The current snapshot ends at FY2026 Q3. For corrections within that window, update the source CSV with the revised figures and filing links, then repeat the rebuild above.

When Target reports FY2026 Q4, add the annual filing to the source CSV. Extend the period checks in Notebooks 01 and 02 and the expected quarter index in `src/prepare_dashboard.py`. Derive Q4 flows by subtracting nine-month totals from annual totals. Use the reported year-end balances directly.

Update `dashboard/app.py` to show Q4 and FY2026 as reported results. Preserve the original forecast assumptions for comparison with actuals and update the forecast logic, labels and methodology before rolling forward to another period.

Rerun the notebooks and preparation script, review the audit and reconcile annual totals to the filing. Test the dashboard locally, then commit and push the revised source, notebooks, code and both dashboard CSVs together. Verify the updated period in the deployed app.

The [scenario table](data/dashboard/target_q4_scenarios.csv) contains three alternative Q4 forecasts. Columns prefixed with `fy2026_` already include the first nine months. Select one scenario at a time.

Git ignores local downloads and intermediate audit files under data/raw and data/processed.
