"""FY2026 Q4 sensitivities using reported nine-month actuals."""
import pandas as pd

METRICS = ["net_sales", "operating_income", "operating_cash_usd_m", "free_cash_flow"]


def forecast(history, custom=None):
    reported = history.query("fiscal_year == 2026").set_index("quarter")
    if reported.index.tolist() != [1, 2, 3]:
        raise ValueError("Expected FY2026 Q1–Q3 actuals only.")
    prior_q4 = history.set_index(["fiscal_year", "quarter"]).loc[(2025, 4)]
    detail_26 = reported
    metrics = METRICS
    assumptions = pd.DataFrame({
        "Annual sales growth": [0.05, 0.06, 0.07],
        "Annual operating margin": [0.057, 0.062, 0.067],
        "Annual capex": [5200, 5000, 4800],
        "Inventory release": [0.12, 0.17, 0.21],
        "Payables reduction": [0.12, 0.08, 0.05],
    }, index=["Downside", "Base", "Upside"])
    if custom is not None:
        assumptions.loc["Custom"] = custom
    annual_sales = history.query("fiscal_year == 2025 and quarter == 0").net_sales.item()
    nine = reported[metrics].sum()
    cases = pd.DataFrame(index=assumptions.index)
    cases["net_sales"] = annual_sales * (1 + assumptions["Annual sales growth"]) - nine.net_sales
    cases["operating_income"] = (cases.net_sales + nine.net_sales) * assumptions["Annual operating margin"] - nine.operating_income
    cases["margin_pct"] = 100 * cases.operating_income / cases.net_sales
    cases["capex"] = assumptions["Annual capex"] - reported.capex.sum()
    assert (cases.capex + reported.capex.sum()).eq(assumptions["Annual capex"]).all()
    nonoperating = prior_q4.pretax_income - prior_q4.operating_income
    other_cash = prior_q4.operating_cash_usd_m - prior_q4.net_earnings - prior_q4.inventory_change - prior_q4.payables_change
    cases["net_earnings"] = (cases.operating_income + nonoperating) * (1 - 0.231)
    cases["inventory_effect"] = detail_26.inventory.iloc[-1] * assumptions["Inventory release"]
    cases["payables_effect"] = -detail_26.accounts_payable.iloc[-1] * assumptions["Payables reduction"]
    cases["operating_cash_usd_m"] = cases.net_earnings + other_cash + cases.inventory_effect + cases.payables_effect
    cases["free_cash_flow"] = cases.operating_cash_usd_m - cases.capex
    full_year = cases[metrics].add(nine, axis=1)
    assert (full_year.operating_cash_usd_m - assumptions["Annual capex"]).sub(full_year.free_cash_flow).abs().lt(1e-8).all()
    return assumptions, cases, full_year
