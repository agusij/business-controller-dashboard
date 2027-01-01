# Business Controller Dashboard

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-Analytics-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Charts-3F4F75?logo=plotly&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebooks-F37626?logo=jupyter&logoColor=white)

How do changes in sales, margins and working capital explain Target's operating cash flow? This interactive dashboard uses SEC filings from FY2024 through FY2026 Q3. The FY2026 Q4 scenarios are illustrative estimates, independent of Target's guidance.

**[Live demo on Streamlit](https://agusij-business-controller.streamlit.app/)**

## Dashboard preview and findings

### Executive overview

In the first nine months of FY2026, operating profit rose **$1,630m** year over year. Excluding the FY2025 settlement gain and FY2026 tariff refunds, the increase was **$928m**. Free cash flow rose **$1,322m** as higher operating cash flow more than offset increased capital spending.

![Executive overview showing nine-month results, Q4 cash scenarios and reported versus adjusted operating profit](docs/screenshots/executive-overview.png)

### Forecast & scenarios

The Q4 downside case projects **−$124m** in free cash flow compared with **$1,977m** in the base case. A smaller inventory release and larger supplier payments account for **68%** of the $2,101m gap. Holding other assumptions fixed, cash break-even requires releasing **12.77%** of Q3 inventory versus **12%** in the downside case.

![Q4 downside scenario showing the cash break-even threshold, three scenario comparisons and cash flow changes versus base](docs/screenshots/forecast-scenarios.png)

## Data pipeline

```mermaid
flowchart TD
    A["Target SEC filings"] --> B["Source CSV with filing links"]
    B --> C["01 · Extract quarterly figures"]
    C --> D["02 · Audit and reconcile"]
    D --> E["03 · Analyze financial trends"]
    D --> F["04 · Test forecast and explore scenarios"]
    D --> G["Prepare dashboard data"]
    H["Shared forecast model"] --> F
    H --> G
    G --> I["Actuals and scenario CSVs"]
    I --> J["Streamlit dashboard"]
    H --> J
```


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

## License

The project's original code and documentation are available under the [MIT License](LICENSE). Target's financial data and SEC filings are outside the scope of this license. The license grants no additional rights to third-party material.
