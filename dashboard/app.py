"""Target executive overview using the published dashboard tables."""
from pathlib import Path

import sys
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.forecast import forecast as scenario_model

DATA = ROOT / "data/dashboard"
COMPANY = "https://www.sec.gov/Archives/edgar/data/27419/000002741926000016/tgt-20260131.htm"
MEASURES = {
    "net_sales": "Net sales",
    "operating_income": "Operating profit",
    "net_earnings": "Net earnings",
    "operating_cash_usd_m": "Operating cash flow",
    "capex": "Capital spending",
    "free_cash_flow": "Free cash flow",
}


def actuals(data, year, period, fields=MEASURES):
    """Use either a reported annual row or the selected quarters."""
    rows = data.loc[data.fiscal_year.eq(year)]
    if period in ("First six months", "First nine months"):
        count = 2 if period == "First six months" else 3
        rows = rows.loc[rows.quarter.between(1, count)]
        if len(rows) != count:
            raise ValueError("Incomplete nine-month period")
    else:
        quarter = 0 if period == "Full year" else int(period[1])
        rows = rows.loc[rows.quarter.eq(quarter)]
        if len(rows) != 1:
            raise ValueError("Missing or duplicate reporting period")
    return rows[list(fields)].sum()


def projection(scenario, period, nine_months):
    values = scenario[list(MEASURES)].astype(float)
    if period == "Full year":
        values = values + nine_months
        for field in ("net_sales", "operating_income", "operating_cash_usd_m", "free_cash_flow"):
            if abs(values[field] - scenario["fy2026_" + field]) > 0.00001:
                raise ValueError("Scenario totals do not reconcile")
    return values


def money(value):
    return f"{'−' if value < 0 else ''}${abs(value):,.0f}m"


def signed_money(value):
    sign = "-" if value < 0 else "+" if value > 0 else ""
    return f"{sign}${abs(value):,.0f}m YoY"


def change_chart(changes, dark, labels=MEASURES):
    fields = [field for field in labels if field != "capex"]
    values = changes[fields]
    chart = go.Figure(go.Bar(
        x=values, y=[labels[field] for field in fields], orientation="h",
        marker_color=[("#ff938b" if dark else "#b94740") if value < 0
                      else ("#60d4cf" if dark else "#087f83") for value in values],
        text=[signed_money(value).removesuffix(" YoY").replace("-", "−") for value in values], textposition="outside",
        cliponaxis=False, hovertemplate="%{y}<br>%{x:+,.1f} million USD<extra></extra>",
    ))
    extent = max(abs(values)) or 1
    padding = extent * 0.32
    low = min(0, values.min() - padding) if values.min() < 0 else 0
    high = max(0, values.max() + padding) if values.max() > 0 else 0
    chart.update_layout(template="plotly_dark" if dark else "plotly_white",
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        height=315, margin=dict(l=5, r=10, t=10, b=35),
                        xaxis=dict(title="Change in USD millions", range=[low, high], tickformat=",.0f"),
                        yaxis=dict(autorange="reversed", ticklabelstandoff=8))
    st.plotly_chart(chart, theme=None, width="stretch", config={"displaylogo": False})


def apply_theme(dark):
    background, surface, ink, muted, border = (
        ("#101823", "#192435", "#e6effc", "#adbed2", "#334358") if dark else
        ("#f4f6fa", "#ffffff", "#172842", "#56667a", "#dce3ed")
    )
    positive, positive_bg, negative, negative_bg = (
        ("#91e5c4", "#123e35", "#ffb9b3", "#48282e") if dark else
        ("#096144", "#dcf4e9", "#992c29", "#fce5e3")
    )
    st.html(f"""<style>
    .stApp, [data-testid="stHeader"] {{background:{background};color:{ink}}}
    .stApp :is(h1,h2,h3,p,label,summary,button,[data-testid="stMetricValue"]) {{color:{ink}}}
    .stApp [role="tab"][aria-selected="true"] p {{color:{"#60d4cf" if dark else "#006c72"}}}
    .stApp [role="tablist"] {{border-color:{border}}}
    .stApp [data-testid="stCaptionContainer"] {{opacity:1 !important;color:{muted} !important}}
    .stApp [data-testid="stCaptionContainer"] p {{color:{muted} !important;opacity:1}}
    .stApp [data-testid="stMetricDelta"] {{background:{positive_bg};color:{positive}}}
    .stApp [data-testid="stMetricDelta"]:has([data-testid="stMetricDeltaIcon-Down"]) {{
        background:{negative_bg};color:{negative}
    }}
    .stApp .st-key-capital_spending [data-testid="stMetricDelta"],
    .stApp [class*="st-key-working_days_"] [data-testid="stMetricDelta"] {{
        color:{ink};background:{"#334358" if dark else "#e6edf5"}
    }}
    .stApp [data-testid="stMetricDelta"] :is(p,svg) {{color:inherit}}
    .stApp [data-testid="stSelectbox"] [role="group"],
    [role="listbox"], [role="option"], [data-rac][role="dialog"] {{
        background:{surface} !important;color:{ink} !important;border-color:{border} !important
    }}
    .stApp [data-testid="stSelectbox"] :is(input,button,svg), [role="option"] * {{
        color:{ink} !important;background:transparent
    }}
    [role="option"]:is(:hover,[data-focused],[aria-selected="true"]) {{
        background:{"#2b4257" if dark else "#e1edf6"} !important
    }}
    .stApp label:has([role="switch"]) > span + div {{
        background:{"#087f83" if dark else "#66788d"} !important
    }}
    .stApp label:has([role="switch"]) > span + div > div {{background:#fff !important}}
    .stApp [data-testid="stMainBlockContainer"] {{padding-top:4.7rem;max-width:1440px}}
    .stApp h1 {{font-size:clamp(1.7rem,3vw,2.1rem);padding:0}}
    .stApp h2 {{font-size:1.55rem;padding:.25rem 0}}
    .stApp h3 {{font-size:1.15rem}}
    @media (max-width: 1080px) {{
        .stApp [data-testid="stHorizontalBlock"]:has(.st-key-overview_results) {{
            flex-direction:column
        }}
        .stApp [data-testid="stHorizontalBlock"]:has(.st-key-overview_results) > [data-testid="stColumn"] {{
            width:100% !important;flex:1 1 auto !important
        }}
    }}
    @media (max-width: 700px) {{
        .stApp [data-testid="stMetric"] {{padding:.65rem .85rem}}
        .stApp [data-testid="stMetricValue"] p {{font-size:1.45rem}}
        .stApp [data-testid="stTable"] :is(th,td) {{padding:.4rem;font-size:.85rem}}
    }}
    .stApp [data-testid="stMetricValue"] p {{font-size:clamp(1.5rem,2.4vw,2rem);font-variant-numeric:tabular-nums}}
    .stApp [data-testid="stMetric"] {{border-color:{border}}}
    .stApp [data-testid="stVerticalBlock"] {{border-color:{border}}}
    .stApp [data-testid="stAlertContainer"] p {{color:{ink} !important}}
    .stApp [data-testid="stHeadingWithActionElements"] a {{color:{muted}}}
    .stApp [data-testid="stVerticalBlockBorderWrapper"], .stApp [data-testid="stMetric"],
    .stApp details, .stApp summary {{
        background:{surface};color:{ink};border-color:{border}
    }}
    .stApp [data-testid="stAlertContainer"] {{background:{surface};color:{ink};border:1px solid {border}}}
    .stApp [data-testid="stTable"] :is(table,th,td) {{
        background:{surface};color:{ink};border-color:{border};font-variant-numeric:tabular-nums
    }}
    .stApp [data-testid="stTable"] :is(th,td) {{padding:.52rem .7rem}}
    .stApp [data-testid="stTable"] :is(th,td):not(:first-child) {{text-align:right}}
    .stApp [data-testid="stTable"] th {{color:{muted}}}
    .stApp .st-key-overview_results :is(td,th):not(:first-child) p {{text-align:right;white-space:nowrap}}
    @media (max-width: 480px) {{
        .stApp .st-key-overview_results :is(td,th) {{padding:.35rem .2rem}}
        .stApp .st-key-overview_results :is(td,th) p {{font-size:.77rem}}
    }}
    .stApp a {{color:{"#60d4cf" if dark else "#006c72"}}}
    </style>""")


PROFIT_FIELDS = {
    "net_sales": "Net sales",
    "cost_of_sales": "Cost of sales",
    "sga": "SG&A",
    "da_outside_cost_of_sales": "Other D&A",
    "operating_income": "Operating profit",
}


def profit_basis(data, year, period, values, exclusions):
    result = values.copy()
    if not exclusions or (year == 2026 and period == "Q4"):
        return result
    scope = "First nine months" if year == 2026 and period == "Full year" else period
    items = actuals(data, year, scope, ["settlement_gain_usd_m", "tariff_refunds"])
    items = items.where(items.index.isin(exclusions), 0)
    result["operating_income"] -= items.sum()
    if "sga" in result:
        result["sga"] += items.settlement_gain_usd_m
        result["cost_of_sales"] += items.tariff_refunds
    return result


def render_profitability(data, year, period, current, previous, forecast, dark):
    settlement, refunds = st.columns(2)
    exclusions = []
    if settlement.toggle("Exclude settlement gain", key="exclude_settlement"):
        exclusions.append("settlement_gain_usd_m")
    if refunds.toggle("Exclude tariff refunds", key="exclude_refunds"):
        exclusions.append("tariff_refunds")
    st.caption("FY2025 Q1 settlement gain $593m · FY2026 tariff refunds $994m in Q2 and $301m in Q3")
    if not forecast:
        current = actuals(data, year, period, PROFIT_FIELDS)
    previous = actuals(data, year - 1, period, PROFIT_FIELDS)
    reported_profit = [previous.operating_income, current.operating_income]
    current = profit_basis(data, year, period, current, exclusions)
    previous = profit_basis(data, year - 1, period, previous, exclusions)
    removed = [reported_profit[0] - previous.operating_income, reported_profit[1] - current.operating_income]
    basis = "Adjusted" if any(removed) else "Reported"
    if forecast:
        basis = "Adjusted estimate" if any(removed) else "Forecast"
    st.markdown(f"**{basis}** · FY{year} vs FY{year - 1} · {period}")
    if exclusions:
        if any(removed):
            st.caption(f"Operating profit adjustments · FY{year - 1} {money(-removed[0])} · FY{year} {money(-removed[1])}")
        else:
            st.caption("The selected adjustments have no impact in this period.")
    delta = current - previous
    margin = 100 * current.operating_income / current.net_sales
    prior_margin = 100 * previous.operating_income / previous.net_sales
    cards = st.columns(4)
    cards[0].metric("Net sales", money(current.net_sales), signed_money(delta.net_sales), border=True)
    cards[1].metric("Operating profit", money(current.operating_income), signed_money(delta.operating_income), border=True)
    cards[2].metric("Operating margin", f"{margin:.2f}%", f"{margin - prior_margin:+.2f} pp YoY", border=True)
    if forecast:
        growth = 100 * delta.net_sales / previous.net_sales
        cards[3].metric("Sales growth", f"{growth:+.2f}%", border=True)
    else:
        gross = 100 * (1 - current.cost_of_sales / current.net_sales)
        prior_gross = 100 * (1 - previous.cost_of_sales / previous.net_sales)
        cards[3].metric("Gross margin", f"{gross:.2f}%", f"{gross - prior_gross:+.2f} pp YoY", border=True)

    left, right = st.columns([1.2, 1], gap="medium")
    label = f"FY{year} estimate" if forecast else f"FY{year}"
    with left.container(border=True):
        if forecast:
            st.subheader("Operating profit comparison")
            st.caption("Q4 scenarios specify sales and operating margin. Expense detail is available for reported periods.")
            change_chart(delta, dark, {"net_sales": "Net sales", "operating_income": "Operating profit"})
        else:
            st.subheader("Operating profit bridge")
            st.caption("How sales and expenses changed profit versus last year")
            drivers = delta.drop("operating_income").copy()
            drivers.iloc[1:] *= -1
            if abs(drivers.sum() - delta.operating_income) > 0.001:
                raise ValueError("Operating profit bridge does not reconcile")
            change_chart(drivers, dark, {k: PROFIT_FIELDS[k] for k in drivers.index})
    with right.container(border=True):
        st.subheader("Income statement")
        fields = ["net_sales", "operating_income"] if forecast else list(PROFIT_FIELDS)
        table = pd.DataFrame({f"FY{year - 1}": previous[fields], label: current[fields]}).rename(index=PROFIT_FIELDS)
        st.table(table.style.format(money))

        if not forecast:
            st.caption("Other D&A excludes depreciation already included in cost of sales.")


def cash_components(data, year, period, values, scenario=None):
    if scenario is None:
        effects = actuals(data, year, period, ["inventory_change", "payables_change"])
        inventory, payables = effects.inventory_change, effects.payables_change
    else:
        inventory, payables = scenario.inventory_effect, scenario.payables_effect
        if period == "Full year":
            actual = actuals(data, year, "First nine months", ["inventory_change", "payables_change"])
            inventory += actual.inventory_change
            payables += actual.payables_change
    other = values.operating_cash_usd_m - values.net_earnings - inventory - payables
    return pd.Series({
        "Net earnings": values.net_earnings,
        "Inventory": inventory,
        "Payables": payables,
        "Other adjustments": other,
        "Operating cash": values.operating_cash_usd_m,
        "Capital spending": -values.capex,
        "Free cash flow": values.free_cash_flow,
    })


def render_cash_flow(data, year, period, current, previous, scenario, dark):
    current_bridge = cash_components(data, year, period, current, scenario)
    prior_bridge = cash_components(data, year - 1, period, previous)
    changes = current - previous
    cards = st.columns(4)
    for card, field in zip(cards, ["operating_cash_usd_m", "capex", "free_cash_flow", "net_earnings"]):
        target = card.container(key="capital_spending") if field == "capex" else card
        target.metric(MEASURES[field], money(current[field]), signed_money(changes[field]),
                      delta_color="off" if field == "capex" else "normal", border=True)

    mode = st.radio("Bridge view", ["Earnings to free cash flow", "Year-over-year change"], horizontal=True)
    bridge = current_bridge if mode == "Earnings to free cash flow" else current_bridge - prior_bridge
    if abs(bridge.iloc[:4].sum() - bridge.iloc[4]) > 0.001 or abs(bridge.iloc[4:6].sum() - bridge.iloc[6]) > 0.001:
        raise ValueError("Cash flow bridge does not reconcile")
    left, right = st.columns([1.2, 1], gap="medium")
    with left.container(border=True):
        st.subheader("Cash flow bridge")
        st.caption(f"FY{year} · {period} · USD millions" if mode == "Earnings to free cash flow"
                   else f"FY{year} less FY{year - 1} · {period} · USD millions")
        colors = ("#60d4cf", "#ff938b", "#9eb8de") if dark else ("#087f83", "#b94740", "#36567c")
        chart = go.Figure(go.Waterfall(
            orientation="h", y=bridge.index,
            measure=["absolute", "relative", "relative", "relative", "total", "relative", "total"],
            x=bridge.to_list(), text=[money(v) for v in bridge], textposition="outside",
            cliponaxis=False, connector={"line": {"color": "#8291a3"}},
            increasing_marker_color=colors[0], decreasing_marker_color=colors[1],
            totals_marker_color=colors[2], hovertemplate="%{y}<br>%{text}<extra></extra>",
        ))
        steps = bridge.drop(["Operating cash", "Free cash flow"]).cumsum()
        padding = max(steps.abs().max(), 1) * 0.42
        chart.update_layout(template="plotly_dark" if dark else "plotly_white",
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            height=365, margin=dict(l=5, r=8, t=10, b=35),
                            yaxis=dict(autorange="reversed", ticklabelstandoff=8),
                            xaxis=dict(range=[min(0, steps.min()) - padding, max(0, steps.max()) + padding],
                                       tickformat=",.0f"))
        st.plotly_chart(chart, theme=None, width="stretch", config={"displaylogo": False})
    with right.container(border=True):
        st.subheader("Cash flow comparison")
        label = f"FY{year} estimate" if scenario is not None else f"FY{year}"
        table = pd.DataFrame({f"FY{year - 1}": prior_bridge, label: current_bridge})
        st.table(table.style.format(money))
        st.caption("Capital spending is shown as a cash outflow in the bridge and table.")
    st.caption("Other adjustments include noncash items and changes in other operating accounts.")
    if scenario is not None:
        st.caption("Q4 inventory and payables effects are estimates. Other Q4 adjustments use FY2025 Q4 levels.")


def render_working_capital(data, dark):
    quarters = data.loc[data.quarter.gt(0)].set_index(["fiscal_year", "quarter"]).sort_index()
    year_filter, period_filter = st.columns(2)
    def select_year():
        st.session_state.year = st.session_state.wc_year

    def select_quarter():
        st.session_state.period = f"Q{st.session_state.wc_quarter}"

    year = year_filter.selectbox("Fiscal year", [2026, 2025], format_func=lambda y: f"FY{y}",
                                 key="wc_year", on_change=select_year)
    available = quarters.loc[year].index.tolist()
    requested = st.session_state.get("period", "First nine months")
    target = int(requested[1]) if requested.startswith("Q") else (3 if requested == "First nine months" else 4)
    if target not in available:
        st.caption(f"FY{year} {requested} includes a forecast. Showing the latest reported quarter, Q{available[-1]}.")
    elif not requested.startswith("Q"):
        st.caption(f"{requested} ends in Q{target}. Working capital compares individual quarters.")
    st.session_state.wc_quarter = target if target in available else available[-1]
    quarter = period_filter.selectbox("Quarter", available, format_func=lambda q: f"Q{q}",
                                      key="wc_quarter", on_change=select_quarter)
    prior = quarters.loc[(year - 1, quarter)]
    current = quarters.loc[(year, quarter)]
    st.caption(f"FY{year} Q{quarter} vs FY{year - 1} Q{quarter} · Reported quarters through FY2026 Q3")
    cards = st.columns(4)
    for card, field, label in zip(cards[:2], ["inventory_days", "estimated_payable_days"],
                                  ["Inventory days", "Estimated payable days"]):
        card.container(key="working_days_" + field).metric(label, f"{current[field]:.1f} days", f"{current[field] - prior[field]:+.1f} days YoY",
                    delta_color="off", border=True)
    for card, field, label in zip(cards[2:], ["inventory_change", "payables_change"],
                                  ["Inventory cash effect", "Payables cash effect"]):
        card.metric(label, money(current[field]), signed_money(current[field] - prior[field]), border=True)

    left, right = st.columns([1.2, 1], gap="medium")
    with left.container(border=True):
        st.subheader("Working capital days")
        metric = st.radio("Measure", ["Inventory days", "Estimated payable days"], horizontal=True)
        field = "inventory_days" if metric == "Inventory days" else "estimated_payable_days"
        chart = go.Figure()
        for fy, color in zip([year - 1, year], ["#8b9bb1", "#60d4cf" if dark else "#087f83"]):
            series = quarters.loc[fy, field]
            chart.add_bar(name=f"FY{fy}", x=[f"Q{i}" for i in series.index], y=series,
                          marker_color=color, marker_opacity=[1 if i == quarter else 0.62 for i in series.index],
                          text=[f"{v:.1f}" for v in series],
                          textposition="outside", hovertemplate="%{x} · %{y:.2f} days<extra>%{fullData.name}</extra>")
        chart.update_layout(barmode="group", template="plotly_dark" if dark else "plotly_white",
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            height=310, margin=dict(l=5, r=8, t=15, b=15),
                            legend=dict(orientation="h", y=1.15), yaxis=dict(range=[0, 85], title="Days"))
        st.plotly_chart(chart, theme=None, width="stretch", config={"displaylogo": False})
        st.caption(f"Q{quarter} highlighted · " + ("FY2026 actuals through Q3" if year == 2026 else "All four quarters reported"))
    with right.container(border=True):
        st.subheader(f"Q{quarter} comparison")
        rows = {"Inventory days": "inventory_days", "Payable days (est.)": "estimated_payable_days",
                "Closing inventory": "inventory", "Closing payables": "accounts_payable",
                "Inventory cash effect": "inventory_change", "Payables cash effect": "payables_change"}
        table = pd.DataFrame({
            f"FY{fy}": [f"{row[field]:.1f} days" if field.endswith("_days") else money(row[field])
                        for field in rows.values()]
            for fy, row in [(year - 1, prior), (year, current)]
        }, index=rows.keys())
        st.table(table)
        st.caption("Cash effects use reported cash flow adjustments. Positive values add cash.")
    st.caption("Days use the average opening and closing balance divided by quarterly cost of sales, multiplied by 91 days. Payable days are estimates because cost of sales is a proxy for purchases.")


def render_forecast(data, dark):
    st.caption("FY2026 Q1–Q3 actuals · Q4 forecast · No additional tariff refunds assumed")
    period = st.radio("Forecast period", ["Q4", "FY2026"], horizontal=True,
                      index=int(st.session_state.get("period") == "Full year"), key="forecast_period")
    presets, _, _ = scenario_model(data)
    selected = st.selectbox("Scenario", [*presets.index, "Custom"], index=1, key="forecast_case")
    if selected != "Custom":
        st.session_state.scenario = selected
    else:
        st.caption("Custom inputs apply on this page. Other pages use the selected Q4 preset.")
    indicator = st.empty()
    custom = None
    if selected == "Custom":
        st.caption("Annual targets include the first nine months. Working capital assumptions apply to Q4 only.")
        controls = [
            ("Annual sales growth", -10.0, 20.0, 0.1),
            ("Annual operating margin", 4.0, 10.0, 0.1),
            ("Annual capex", 3800, 7000, 50),
            ("Inventory release", 0.0, 40.0, 1.0),
            ("Payables reduction", 0.0, 40.0, 1.0),
        ]
        defaults = {label: round(presets.loc["Base", label] * 100, 1) for label, *_ in controls}
        defaults["Annual capex"] = int(presets.loc["Base", "Annual capex"])
        saved = st.session_state.setdefault("custom_values", defaults.copy())

        def reset():
            saved.update(defaults)
            for name, value in defaults.items():
                st.session_state["slider_" + name] = value

        st.button("Reset to base", on_click=reset)
        custom = {}
        for label, low, high, step in controls:
            scale = 1 if label == "Annual capex" else 100
            key = "slider_" + label
            value = st.slider(label + (" ($m)" if scale == 1 else " (%)"), low, high,
                              saved[label], step=step, key=key)
            saved[label] = value
            custom[label] = value / scale
    assumptions, q4, annual = scenario_model(data, custom)
    inventory = data.loc[(data.fiscal_year == 2026) & (data.quarter == 3), "inventory"].item()
    release = assumptions.loc[selected, "Inventory release"]
    threshold = release - q4.loc[selected, "free_cash_flow"] / inventory
    if threshold <= 0:
        message = "No inventory release is needed for Q4 free cash flow to stay nonnegative."
    elif threshold > 1:
        message = "Even releasing all Q3 inventory would leave Q4 free cash flow negative."
    else:
        message = f"Q4 cash break-even requires releasing {threshold:.2%} of Q3 inventory."
    indicator.info(f"{message} {selected} assumes {release:.1%}. All other assumptions held fixed.")
    annual["capex"] = assumptions["Annual capex"]
    results = q4 if period == "Q4" else annual
    results["margin_pct"] = 100 * results.operating_income / results.net_sales
    chosen = results.loc[selected]
    base = results.loc["Base"]
    cards = st.columns(4)
    for card, field in zip(cards, ["net_sales", "operating_income", "operating_cash_usd_m", "free_cash_flow"]):
        difference = chosen[field] - base[field]
        delta = signed_money(difference).replace("YoY", "vs base") if difference else None
        card.metric(MEASURES[field], money(chosen[field]), delta, border=True)
    st.caption(f"{selected} · {period} operating margin {chosen.margin_pct:.2f}% · Capital spending {money(chosen.capex)}")
    left, right = st.columns([1.2, 1], gap="medium")
    with left.container(border=True):
        st.subheader(f"{period} scenario comparison")
        st.caption("USD millions")
        fig = go.Figure()
        for field, color in zip(["operating_income", "free_cash_flow"],
                                ["#9eb8de", "#60d4cf"] if dark else ["#36567c", "#087f83"]):
            fig.add_bar(name=MEASURES[field], x=results.index, y=results[field], marker_color=color,
                        text=[money(v) for v in results[field]], textposition="outside", cliponaxis=False,
                        hovertemplate="%{x} · %{y:,.1f} million USD<extra>%{fullData.name}</extra>")
        scale = results[["operating_income", "free_cash_flow"]].abs().max().max()
        fig.update_layout(barmode="group", template="plotly_dark" if dark else "plotly_white",
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          height=350, margin=dict(l=5, r=8, t=45, b=20),
                          legend=dict(orientation="h", y=1.12, x=0),
                          yaxis=dict(tickformat=",.0f", range=[
                              min(0, results.free_cash_flow.min(), results.operating_income.min()) - 0.1 * scale,
                              max(results.free_cash_flow.max(), results.operating_income.max()) + 0.15 * scale
                          ]))
        st.plotly_chart(fig, theme=None, width="stretch", config={"displayModeBar": False})
    with right.container(border=True):
        if selected == "Base":
            st.subheader("Q4 base cash flow")
            effects = q4.loc["Base"]
        else:
            st.subheader("Free cash flow vs base")
            effects = q4.loc[selected] - q4.loc["Base"]
        drivers = pd.Series({"Net earnings": effects.net_earnings, "Inventory": effects.inventory_effect,
                             "Payables": effects.payables_effect, "Capital spending": -effects.capex})
        if selected == "Base":
            drivers["Other adjustments"] = effects.operating_cash_usd_m - effects.net_earnings - effects.inventory_effect - effects.payables_effect
        if abs(drivers.sum() - effects.free_cash_flow) > 0.001:
            raise ValueError("Scenario cash changes do not reconcile")
        drivers["Free cash flow" if selected == "Base" else "Total change"] = effects.free_cash_flow
        st.table(drivers.rename("Q4 amount" if selected == "Base" else "Q4 impact").to_frame().style.format(money))
        st.caption("All scenarios share the same nine months of actuals. Q4 drives the full-year difference.")
    with st.expander("Scenario assumptions and methodology"):
        st.table(assumptions.T.style.format(lambda v: f"{v:.1%}" if v < 1 else money(v)))
        st.write("The base uses Target’s approximate annual outlook. Inventory release and payables reduction are estimates based on Q3 closing balances. The model uses a 23.1% tax rate and holds other cash adjustments at FY2025 Q4 levels.")
        st.write("Free cash flow equals operating cash flow less capital spending. The scenarios are illustrative and have no assigned probabilities.")


def render_documentation():
    st.header("Documentation & methodology")
    st.markdown(
        "Target Corporation sells everyday essentials and general merchandise through U.S. stores "
        "and digital channels. Holiday sales make Q4 unusually large, so compare matching fiscal periods."
    )
    st.caption("USD millions · Actuals through October 31, 2026 · FY2026 Q4 is a forecast")
    st.subheader("Reading the dashboard")
    st.markdown(
        "**Executive overview** compares the selected period with the same period a year earlier. "
        "Use Trend measure to switch between sales, operating margin and free cash flow. "
        "The chart shows the quarterly history. A striped bar marks the selected forecast."
    )
    st.markdown(
        "**Try the first nine months of FY2026.** Operating profit rose $1,630m. "
        "After excluding the two unusual items, the increase was $928m. "
        "Free cash flow rose $1,322m because operating cash increased $2,242m "
        "and capital spending increased $920m."
    )
    with st.expander("Profitability and adjustments", expanded=True):
        st.markdown(
            "**Gross margin** measures the share of sales left after cost of sales. "
            "**Operating profit** also deducts selling, general and administrative expenses (SG&A) "
            "and depreciation and amortization outside cost of sales. "
            "**Operating margin** divides operating profit by net sales. "
            "A move from 5.03% to 6.79% is a gain of 1.76 percentage points (pp)."
        )
        st.markdown(
            "Use the two switches independently. Excluding the FY2025 Q1 settlement adds $593m "
            "back to SG&A. Excluding FY2026 tariff refunds adds $994m in Q2 and $301m in Q3 "
            "back to cost of sales. Each adjustment reduces operating profit in the affected period. "
            "The bridge shows how sales and expense changes contributed to profit. "
            "Forecasts use sales growth in place of gross margin because Q4 expense detail is unavailable."
        )
    with st.expander("Cash flow and working capital"):
        st.markdown(
            "**Net earnings** are profit after tax. The cash bridge adds noncash adjustments "
            "and changes in operating accounts to reach **operating cash flow**. "
            "Subtract capital spending to get **free cash flow**. The spending KPI shows a positive "
            "amount and the bridge shows the outflow as negative. Select Year to date to include "
            "earlier quarters, or Year-over-year change to compare each driver with last year."
        )
        st.markdown(
            "**Inventory days** and **estimated payable days** use the average opening and closing "
            "balance divided by quarterly cost of sales, multiplied by 91 days. Higher inventory days "
            "indicate slower turnover. Payable days use cost of sales as a proxy for purchases, "
            "so a change alone cannot establish supplier terms. Cash effects use the reported cash "
            "adjustments. Positive effects add cash. Working capital uses individual reported quarters "
            "and falls back to Q3 for FY2026 Q4."
        )
    with st.expander("Forecasts and cash break-even"):
        st.markdown(
            "Choose Q4 for the forecast alone or FY2026 for nine months of actuals plus Q4. "
            "Base uses approximately 6% sales growth, 6.2% operating margin and $5,000m of annual "
            "capital spending. Upside and downside vary those targets and the Q4 working capital "
            "assumptions. Custom starts at base and stays on this page during the session. "
            "Reset to base restores all five inputs."
        )
        st.markdown(
            "The model subtracts nine-month results from annual targets. It applies a 23.1% tax "
            "proxy and holds nonoperating income and other cash adjustments at FY2025 Q4 levels. "
            "It assumes no additional tariff refunds. Inventory release adds cash and payables "
            "reduction uses cash, both measured against Q3 closing balances."
        )
        st.markdown(
            "**Cash break-even** is the inventory release needed for zero Q4 free cash flow, "
            "holding other assumptions fixed. The downside case assumes 12% and produces −$124m. "
            "Break-even requires 12.77%. These scenarios have no assigned probabilities."
        )
    with st.expander("Sources and reconciliation"):
        st.markdown(
            "The data comes from Target’s SEC filings. Quarterly cash flows are differences between "
            "successive cumulative amounts. Q4 income equals full-year income less nine months. "
            "Annual comparisons use reported totals. The audit preserves seven $1m rounding "
            "differences and the reported payables adjustments where balance movements differ."
        )
        st.markdown(f"[FY2025 annual report]({COMPANY}) · "
                    "[FY2026 Q3 filing](https://www.sec.gov/Archives/edgar/data/27419/000002741926000053/tgt-20261031.htm) · "
                    "[Q3 earnings call](https://corporate.target.com/getmedia/8c71e165-b8e8-467d-a143-4e353e9e842d/TGT-USQ_Transcript_2026-11-18.pd#page=10)")


st.set_page_config(page_title="Target | Business Controller", layout="wide")
title, theme = st.columns([5, 1], vertical_alignment="center")
title.title("Target · Financial performance")
dark = theme.toggle("Dark mode", value=st.context.theme.type == "dark")
apply_theme(dark)
st.caption("Business Controller  /  FY2024–FY2026 Q3 actuals  /  USD millions")
overview, profitability, cash_flow, working_capital, outlook, documentation = st.tabs(
    ["Executive overview", "Profitability", "Cash flow", "Working capital", "Forecast & scenarios", "Documentation & methodology"], key="page", on_change="rerun"
)
if not profitability.open:
    for key in ("exclude_settlement", "exclude_refunds"):
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]

if not outlook.open:
    for key in ("forecast_case", "forecast_period"):
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]
if not working_capital.open:
    st.session_state.wc_year = st.session_state.get("year", 2026)
if working_capital.open or outlook.open or documentation.open:
    for key in ("year", "period", "scenario", "overview_trend", "wc_quarter"):
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]
    if documentation.open:
        with documentation:
            render_documentation()
        st.stop()
    if outlook.open:
        with outlook:
            render_forecast(pd.read_csv(DATA / "target_performance.csv"), dark)
        st.stop()
    with working_capital:
        render_working_capital(pd.read_csv(DATA / "target_performance.csv"), dark)
    st.stop()

with next(tab for tab in (overview, profitability, cash_flow) if tab.open):
    data = pd.read_csv(DATA / "target_performance.csv")
    scenarios = pd.read_csv(DATA / "target_q4_scenarios.csv").set_index("scenario")
    forecast = st.session_state.get("year", 2026) == 2026 and st.session_state.get("period") in ("Q4", "Full year")
    filters = st.columns(3 if forecast else 2)
    year_filter, period_filter = filters[:2]
    year = year_filter.selectbox("Fiscal year", [2026, 2025], format_func=lambda y: f"FY{y}", key="year")
    period = period_filter.selectbox("Period", ["First nine months", "Q1", "Q2", "Q3", "Q4", "Full year"], key="period")
    if cash_flow.open and period in ("Q2", "Q3", "Q4"):
        if st.radio("Cash flow period", ["Quarter", "Year to date"], horizontal=True) == "Year to date":
            period = {"Q2": "First six months", "Q3": "First nine months", "Q4": "Full year"}[period]
    previous = actuals(data, year - 1, period)
    if forecast:
        choice = filters[2].selectbox("Q4 scenario", ["Base", "Upside", "Downside"], key="scenario")
        if st.session_state.get("forecast_case") != "Custom":
            st.session_state.forecast_case = choice
        st.session_state.forecast_period = "FY2026" if period == "Full year" else "Q4"
        current = projection(scenarios.loc[choice], period, actuals(data, year, "First nine months"))
        scope = "Q4 forecast only" if period == "Q4" else "Nine months actual + Q4 forecast"
        status = f"FY2026 estimate · {choice} scenario · {scope}"
    else:
        current = actuals(data, year, period)
        status = f"Reported results · FY{year} vs FY{year - 1} · {period}"

    if forecast:
        st.info(f"{status} · Compared with FY{year - 1} {period} actuals")
    else:
        st.caption(status)

    changes = current - previous
    margin = 100 * current.operating_income / current.net_sales
    prior_margin = 100 * previous.operating_income / previous.net_sales
if cash_flow.open:
    with cash_flow:
        render_cash_flow(data, year, period, current, previous, scenarios.loc[choice] if forecast else None, dark)
    st.stop()

if profitability.open:
    with profitability:
        render_profitability(data, year, period, current, previous, forecast, dark)
    st.stop()

with overview:
    cards = st.columns(4)
    cards[0].metric("Net sales", money(current.net_sales), signed_money(changes.net_sales), border=True)
    cards[1].metric("Operating margin", f"{margin:.2f}%", f"{margin - prior_margin:+.2f} pp YoY", border=True)
    cards[2].metric("Operating cash flow", money(current.operating_cash_usd_m),
                    signed_money(changes.operating_cash_usd_m), border=True)
    cards[3].metric("Free cash flow", money(current.free_cash_flow),
                    signed_money(changes.free_cash_flow), border=True)

    def change(value):
        return signed_money(value).removesuffix(" YoY").replace("-", "−")

    def movement(value):
        return f"rose {money(value)}" if value > 0 else f"fell {money(-value)}" if value < 0 else "held steady"

    adjusted = profit_basis(data, year, period, current, ["settlement_gain_usd_m", "tariff_refunds"])
    adjusted_prior = profit_basis(data, year - 1, period, previous, ["settlement_gain_usd_m", "tariff_refunds"])
    adjusted_change = adjusted.operating_income - adjusted_prior.operating_income
    st.markdown(f"**Free cash flow {movement(changes.free_cash_flow)} year over year** "
                f"({change(changes.operating_cash_usd_m)} from operations, {change(-changes.capex)} from capital spending).")

    if year == 2026:
        with st.container(border=True):
            st.subheader("FY2026 Q4 cash outlook")
            st.caption("Illustrative free cash flow forecasts for Q4 only · Fixed scenarios")
            for card, case in zip(st.columns(3), ["Downside", "Base", "Upside"]):
                card.metric(case, money(scenarios.loc[case, "free_cash_flow"]))
            downside = scenarios.loc["Downside"]
            fields = ["inventory_effect", "payables_effect", "free_cash_flow"]
            gap = scenarios.loc["Base", fields] - downside[fields]
            working_gap = gap.inventory_effect + gap.payables_effect
            st.markdown(
                f"**Downside vs base.** A smaller inventory release ({money(gap.inventory_effect)}) "
                f"and larger supplier payments ({money(gap.payables_effect)}) explain "
                f"**{working_gap / gap.free_cash_flow:.0%}** of the {money(gap.free_cash_flow)} cash shortfall."
            )
            st.caption(f"FY2026 downside free cash flow remains positive at {money(downside.fy2026_free_cash_flow)}. "
                       "See Forecast & scenarios for the full breakdown.")

    with st.container(border=True):
        st.subheader("Operating profit")
        reported, comparable = st.columns(2)
        label = "Reported" if not forecast else "Forecast" if period == "Q4" else "Full-year estimate"
        reported.metric(label, money(current.operating_income),
                        signed_money(changes.operating_income))
        comparable.metric("Adjusted", money(adjusted.operating_income), signed_money(adjusted_change))
        if forecast and period == "Q4":
            st.caption("Neither the settlement gain nor tariff refunds affect either Q4 period.")
        else:
            st.caption("Adjusted figures exclude the FY2025 settlement gain and FY2026 tariff refunds "
                   "where applicable in both comparison periods.")

    left, right = st.columns([1.2, 1], gap="medium")
    with left.container(border=True):
        st.subheader("Quarterly trend")
        choices = {"Net sales": "net_sales", "Operating margin": "operating_margin_pct", "Free cash flow": "free_cash_flow"}
        metric = st.selectbox("Trend measure", list(choices), key="overview_trend")
        field = choices[metric]
        is_margin = field == "operating_margin_pct"
        chart = go.Figure()
        for fy, color in [(year - 1, "#8b9bb1"), (year, "#60d4cf" if dark else "#087f83")]:
            series = data.loc[(data.fiscal_year == fy) & (data.quarter > 0)].set_index("quarter")[field].astype(float)
            if forecast and fy == year:
                series.loc[4] = scenarios.loc[choice, "margin_pct" if is_margin else field]
            labels = [f"Q{i}" for i in series.index]
            predicted = [forecast and fy == year and i == 4 for i in series.index]
            chart.add_bar(name=f"FY{fy}", x=labels, y=series, marker_color=color,
                          marker_pattern_shape=["/" if flag else "" for flag in predicted],
                          customdata=["Forecast" if flag else "Actual" for flag in predicted],
                          hovertemplate="%{x} · %{customdata}<br>%{y:,.2f}" + ("%" if is_margin else "m USD") + "<extra>%{fullData.name}</extra>")
        chart.update_layout(barmode="group", template="plotly_dark" if dark else "plotly_white",
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            height=300, margin=dict(l=5, r=8, t=35, b=15),
                            legend=dict(orientation="h", y=1.13), yaxis=dict(tickformat=",.0f",
                            ticksuffix="%" if is_margin else "", title=None if is_margin else "USD millions"))
        st.plotly_chart(chart, theme=None, width="stretch", config={"displayModeBar": False})
        st.caption(f"Striped bar · FY2026 Q4 {choice} forecast" if forecast else "Reported quarters only")
    with right.container(border=True, key="overview_results"):
        st.subheader("Financial results")
        label = f"FY{year} est." if forecast else f"FY{year}"
        table = pd.DataFrame({f"FY{year - 1}": previous.map(money), label: current.map(money),
                              "YoY change": changes.map(change)}).rename(index=MEASURES)
        table.loc["Operating margin"] = [f"{prior_margin:.2f}%", f"{margin:.2f}%", f"{margin-prior_margin:+.2f} pp".replace("-", "−")]
        st.table(table)
        st.caption("USD millions · pp = percentage points · Capital spending is a positive outflow")
    if year == 2026 and period in ("First nine months", "Q2", "Q3", "Full year"):
        benefit = actuals(data, year, "First nine months" if forecast else period, ["tariff_refunds"]).tariff_refunds
        st.caption(f"FY2026 operating profit includes {money(benefit)} in reported tariff refunds.")
    if period in ("Q1", "First nine months", "Full year"):
        st.caption("FY2025 operating profit includes a $593m pretax legal settlement gain.")

    with st.expander("About Target and this analysis"):
        st.markdown(
            "Target Corporation is a U.S. retailer selling everyday essentials and general merchandise "
            "through stores and digital channels. It reports these operations as one business segment. "
            "Holiday sales make Q4 especially important, so the overview compares matching fiscal periods."
        )
        st.markdown(
            "Operating margin is operating profit divided by net sales. Free cash flow is operating "
            "cash flow less capital spending. The forecast scenarios use nine months of actual results "
            "and alternative assumptions for Q4."
        )
        st.markdown(f"[Target FY2025 annual report]({COMPANY})")
