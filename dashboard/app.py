"""Target executive overview using the published dashboard tables."""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).resolve().parents[1] / "data/dashboard"
COMPANY = "https://www.sec.gov/Archives/edgar/data/27419/000002741926000016/tgt-20260131.htm"
MEASURES = {
    "net_sales": "Net sales",
    "operating_income": "Operating profit",
    "net_earnings": "Net earnings",
    "operating_cash_usd_m": "Operating cash flow",
    "capex": "Capital spending",
    "free_cash_flow": "Free cash flow",
}


def actuals(data, year, period):
    """Use either a reported annual row or the selected quarters."""
    rows = data.loc[data.fiscal_year.eq(year)]
    if period == "First nine months":
        rows = rows.loc[rows.quarter.between(1, 3)]
        if len(rows) != 3:
            raise ValueError("Incomplete nine-month period")
    else:
        quarter = 0 if period == "Full year" else int(period[1])
        rows = rows.loc[rows.quarter.eq(quarter)]
        if len(rows) != 1:
            raise ValueError("Missing or duplicate reporting period")
    return rows[list(MEASURES)].sum()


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


def change_chart(changes, dark):
    fields = [field for field in MEASURES if field != "capex"]
    values = changes[fields]
    chart = go.Figure(go.Bar(
        x=values, y=[MEASURES[field] for field in fields], orientation="h",
        marker_color=[("#ff938b" if dark else "#b94740") if value < 0
                      else ("#60d4cf" if dark else "#087f83") for value in values],
        text=[signed_money(value).removesuffix(" YoY").replace("-", "−") for value in values], textposition="outside",
        cliponaxis=False, hovertemplate="%{y}<br>%{x:+,.1f} million USD<extra></extra>",
    ))
    extent = max(abs(values))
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
    .stApp [data-testid="stCaptionContainer"] {{opacity:1 !important;color:{muted} !important}}
    .stApp [data-testid="stCaptionContainer"] p {{color:{muted} !important;opacity:1}}
    .stApp [data-testid="stMetricDelta"] {{background:{positive_bg};color:{positive}}}
    .stApp [data-testid="stMetricDelta"]:has([data-testid="stMetricDeltaIcon-Down"]) {{
        background:{negative_bg};color:{negative}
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
    .stApp a {{color:{"#60d4cf" if dark else "#006c72"}}}
    </style>""")


st.set_page_config(page_title="Target | Business Controller", layout="wide")
title, theme = st.columns([5, 1], vertical_alignment="center")
title.title("Target · Financial performance")
dark = theme.toggle("Dark mode", value=st.context.theme.type == "dark")
apply_theme(dark)
st.caption("Business Controller  /  FY2024–FY2026 Q3 actuals  /  USD millions")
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

st.header("Executive overview")
data = pd.read_csv(DATA / "target_performance.csv")
scenarios = pd.read_csv(DATA / "target_q4_scenarios.csv").set_index("scenario")
forecast = st.session_state.get("year", 2026) == 2026 and st.session_state.get("period") in ("Q4", "Full year")
filters = st.columns(3 if forecast else 2)
year_filter, period_filter = filters[:2]
year = year_filter.selectbox("Fiscal year", [2026, 2025], format_func=lambda y: f"FY{y}", key="year")
period = period_filter.selectbox("Period", ["First nine months", "Q1", "Q2", "Q3", "Q4", "Full year"], key="period")
previous = actuals(data, year - 1, period)
if forecast:
    choice = filters[2].selectbox("Q4 scenario", ["Base", "Upside", "Downside"])
    current = projection(scenarios.loc[choice], period, actuals(data, year, "First nine months"))
    scope = "Q4 forecast only" if period == "Q4" else "Nine months actual + Q4 forecast"
    st.info(f"FY2026 estimate · {choice} scenario · {scope}")
else:
    current = actuals(data, year, period)
    st.caption(f"Reported results · FY{year} vs FY{year - 1} · {period}")

changes = current - previous
margin = 100 * current.operating_income / current.net_sales
prior_margin = 100 * previous.operating_income / previous.net_sales
cards = st.columns(4)
cards[0].metric("Net sales", money(current.net_sales), signed_money(changes.net_sales), border=True)
cards[1].metric("Operating margin", f"{margin:.2f}%", f"{margin - prior_margin:+.2f} pp YoY", border=True)
cards[2].metric("Operating cash flow", money(current.operating_cash_usd_m),
                signed_money(changes.operating_cash_usd_m), border=True)
cards[3].metric("Free cash flow", money(current.free_cash_flow),
                signed_money(changes.free_cash_flow), border=True)

left, right = st.columns([1.2, 1], gap="medium")
with left.container(border=True):
    st.subheader("Year-over-year change")
    st.caption(f"FY{year} less FY{year - 1} · {period}")
    change_chart(changes, dark)
with right.container(border=True):
    st.subheader("Financial results")
    label = f"FY{year} estimate" if forecast else f"FY{year}"
    table = pd.DataFrame({f"FY{year - 1}": previous, label: current}).rename(index=MEASURES)
    st.table(table.style.format(money))
    st.caption("USD millions · Capital spending shown as a positive outflow")

if year == 2026 and period in ("First nine months", "Q2", "Q3", "Full year"):
    refunds = data.loc[data.fiscal_year.eq(2026), "tariff_refunds"]
    benefit = refunds.sum() if period in ("First nine months", "Full year") else refunds.iloc[int(period[1]) - 1]
    st.caption(f"FY2026 operating profit includes {money(benefit)} in reported tariff refunds.")
if period in ("Q1", "First nine months", "Full year"):
    st.caption("FY2025 operating profit includes a $593m pretax legal settlement gain.")
