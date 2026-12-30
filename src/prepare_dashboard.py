"""Build the dashboard snapshot after running notebooks 01 and 02."""
from hashlib import sha256
from pathlib import Path

import pandas as pd

from src.forecast import forecast

ROOT = Path(__file__).resolve().parents[1]
KEYS = ["fiscal_year", "quarter"]
FLOWS = [
    "net_sales", "cost_of_sales", "sga", "da_outside_cost_of_sales",
    "operating_income", "net_earnings", "operating_cash_usd_m", "capex",
    "free_cash_flow", "payables_change", "inventory_change",
]


def prepare():
    processed = ROOT / "data/processed"
    quarterly = processed / "target_quarterly.csv"
    audit = pd.read_csv(processed / "target_audit_report.csv")
    digest = sha256(quarterly.read_bytes()).hexdigest()
    if audit.empty or not audit.quarterly_sha256.eq(digest).all():
        raise ValueError("Run Notebook 02 against the current quarterly export.")
    checks = audit.loc[audit.result.eq("Pass")].groupby("check").size()
    if len(checks) != 6 or not checks.eq(11).all():
        raise ValueError("Incomplete quarterly audit.")
    q = pd.read_csv(quarterly).set_index(KEYS).sort_index()
    expected = pd.MultiIndex.from_product([[2024, 2025], range(1, 5)], names=KEYS).append(
        pd.MultiIndex.from_product([[2026], range(1, 4)], names=KEYS)
    )
    pd.testing.assert_index_equal(q.index, expected)
    opening = audit.loc[audit.check.eq("Balance movement vs cash flow")].copy()
    opening["quarter"] = opening.quarter.astype(int)
    opening = opening.pivot(index=KEYS, columns="account", values="opening_usd_m")
    days = (pd.to_datetime(q.end) - pd.to_datetime(q.start)).dt.days + 1
    periods = q[FLOWS + ["inventory", "accounts_payable", "cash_and_equivalents", "pretax_income", "tariff_refunds", "start", "end", "filing_url", "income_url", "income_subtraction_url"]].copy()
    for account, metric in [("inventory", "inventory_days"), ("accounts_payable", "estimated_payable_days")]:
        periods[metric] = (opening[account] + q[account]) / 2 * days / q.cost_of_sales

    # Annual income uses reported totals. Quarterly expenses can differ by rounding.
    source = pd.read_csv(ROOT / "data/source/target_filings.csv")
    reported = source.query("statement == 'income' and period == 'annual'").pivot(
        index="fiscal_year", columns="line_item", values="reported_value"
    )
    annual = q.loc[:2025, FLOWS].groupby(level="fiscal_year").sum()
    annual["pretax_income"] = reported.pretax_income
    annual["tariff_refunds"] = 0
    for field in annual.columns.intersection(reported.columns):
        annual[field] = reported[field]
    annual["start"] = q.start.groupby(level="fiscal_year").first()
    annual[["end", "filing_url", "income_url"]] = q.xs(4, level="quarter")[["end", "filing_url", "income_url"]]
    annual["quarter"] = 0
    data = pd.concat([periods, annual.set_index("quarter", append=True)]).sort_index()
    data["status"] = "Actual"
    data["operating_margin_pct"] = 100 * data.operating_income / data.net_sales
    data["gross_margin_pct"] = 100 * (data.net_sales - data.cost_of_sales) / data.net_sales
    data["settlement_gain_usd_m"] = 0
    data.loc[[(2025, 0), (2025, 1)], "settlement_gain_usd_m"] = 593
    if not (data.operating_cash_usd_m - data.capex).eq(data.free_cash_flow).all():
        raise ValueError("Free cash flow mismatch.")
    if not (data.net_sales - data.cost_of_sales - data.sga - data.da_outside_cost_of_sales).eq(data.operating_income).all():
        raise ValueError("Operating income mismatch.")
    if data[FLOWS].isna().any().any() or periods[["inventory_days", "estimated_payable_days"]].isna().any().any():
        raise ValueError("Incomplete dashboard data.")
    return data.reset_index()


if __name__ == "__main__":
    snapshot = prepare()
    assumptions, cases, full_year = forecast(snapshot)
    scenarios = cases.join(assumptions).join(full_year.add_prefix("fy2026_"))
    scenarios.index.name = "scenario"
    scenarios = scenarios.reset_index()
    scenarios.insert(0, "fiscal_year", 2026)
    scenarios.insert(1, "quarter", 4)
    scenarios.insert(2, "status", "Forecast")
    scenarios.to_csv(ROOT / "data/dashboard/target_q4_scenarios.csv", index=False, float_format="%.6f")
    snapshot.to_csv(ROOT / "data/dashboard/target_performance.csv", index=False, float_format="%.6f")
    print(snapshot[KEYS + ["operating_income", "free_cash_flow"]])
