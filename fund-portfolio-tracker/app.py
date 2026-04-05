"""
Fund Portfolio Tracker — Streamlit App
Built by Juan Mendez
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import date, datetime
from scipy.optimize import brentq
from io import BytesIO

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Fund Portfolio Tracker",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Theme system
# ---------------------------------------------------------------------------
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

THEMES = {
    "dark": {
        "bg": "#0F1724", "bg_secondary": "#1A2332", "card_bg": "#1A2332", "card_border": "#2A3A4E",
        "text": "#FFFFFF", "text_secondary": "#B0BEC5", "text_muted": "#8899AA",
        "accent": "#FFD54F", "accent_secondary": "#3B82F6",
        "success": "#2ecc71", "danger": "#ff6b6b",
        "table_header_bg": "#2A3A4E", "table_row_alt": "#1F2D3D", "table_row": "#1A2332",
        "sidebar_bg": "#0F1724", "sidebar_input_bg": "#1A2332", "sidebar_input_border": "#2A3A4E",
        "chart_text": "#FFFFFF", "chart_grid": "rgba(255,255,255,0.06)",
        "shadow": "0 4px 24px rgba(0,0,0,0.3)",
        "btn_bg": "#E2E8F0", "btn_text": "#0F172A", "btn_hover": "#CBD5E1",
    },
    "light": {
        "bg": "#F8FAFC", "bg_secondary": "#F1F5F9", "card_bg": "#FFFFFF", "card_border": "#E2E8F0",
        "text": "#0F172A", "text_secondary": "#475569", "text_muted": "#64748B",
        "accent": "#3B82F6", "accent_secondary": "#1E293B",
        "success": "#059669", "danger": "#DC2626",
        "table_header_bg": "#EFF6FF", "table_row_alt": "#F8FAFC", "table_row": "#FFFFFF",
        "sidebar_bg": "#FFFFFF", "sidebar_input_bg": "#F1F5F9", "sidebar_input_border": "#CBD5E1",
        "chart_text": "#0F172A", "chart_grid": "rgba(0,0,0,0.08)",
        "shadow": "0 1px 3px rgba(0,0,0,0.06), 0 2px 8px rgba(0,0,0,0.04)",
        "btn_bg": "#1E293B", "btn_text": "#FFFFFF", "btn_hover": "#334155",
    },
}

def t():
    return THEMES[st.session_state.theme]


# ---------------------------------------------------------------------------
# CSS injection
# ---------------------------------------------------------------------------
def inject_css():
    th = t()
    st.markdown(f"""<style>
    /* ── Streamlit internal variables ── */
    :root {{
        --primary-color: {th["accent_secondary"]};
        --background-color: {th["bg"]};
        --secondary-background-color: {th["bg_secondary"]};
        --text-color: {th["text"]};
    }}

    /* ── Global ── */
    .block-container {{ padding-top: 1.5rem; }}
    .stApp, [data-testid="stAppViewContainer"] {{
        background-color: {th["bg"]};
        color: {th["text"]};
    }}

    /* ── Main header ── */
    .main-header {{
        background: linear-gradient(135deg, {th["card_bg"]} 0%, {th["bg_secondary"]} 100%);
        border: 1px solid {th["card_border"]};
        border-radius: 14px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.2rem;
        box-shadow: {th["shadow"]};
    }}
    .main-header h1 {{
        color: {th["text"]} !important;
        font-size: 1.7rem;
        margin: 0 0 0.3rem 0;
    }}
    .main-header p {{
        color: {th["text_secondary"]} !important;
        font-size: 0.9rem;
        margin: 0;
    }}

    /* ── KPI cards ── */
    .kpi-card {{
        background: linear-gradient(135deg, {th["bg"]} 0%, {th["card_bg"]} 100%);
        border: 1px solid {th["card_border"]};
        border-radius: 12px;
        padding: 1.1rem 1.3rem;
        text-align: center;
        box-shadow: {th["shadow"]};
    }}
    .kpi-label {{
        color: {th["text_secondary"]} !important;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.25rem;
    }}
    .kpi-value {{
        font-size: 1.45rem;
        font-weight: 700;
        color: {th["text"]} !important;
    }}
    .kpi-value.green {{ color: {th["success"]} !important; }}
    .kpi-value.red   {{ color: {th["danger"]} !important; }}
    .kpi-value.gold  {{ color: {th["accent"]} !important; }}

    /* ── Company cards ── */
    .company-card {{
        background: linear-gradient(135deg, {th["bg"]} 0%, {th["card_bg"]} 100%);
        border: 1px solid {th["card_border"]};
        border-radius: 12px;
        padding: 1.2rem 1.4rem;
        margin-bottom: 0.8rem;
        box-shadow: {th["shadow"]};
    }}
    .company-card h4 {{ color: {th["text"]} !important; margin: 0 0 0.3rem 0; }}
    .company-card .meta {{ color: {th["text_secondary"]} !important; font-size: 0.82rem; }}

    /* ── Badges ── */
    .badge {{
        display: inline-block;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
    }}
    .badge-active    {{ background: {"#1a3a2a" if th["bg"] == "#0F1724" else "#DCFCE7"}; color: {"#4ade80" if th["bg"] == "#0F1724" else "#059669"} !important; }}
    .badge-exited    {{ background: {"#1a2a3a" if th["bg"] == "#0F1724" else "#DBEAFE"}; color: {"#60a5fa" if th["bg"] == "#0F1724" else "#2563EB"} !important; }}
    .badge-writtenoff {{ background: {"#3a1a1a" if th["bg"] == "#0F1724" else "#FEE2E2"}; color: {th["danger"]} !important; }}

    /* ── Section headers ── */
    .section-header {{
        color: {th["accent"]} !important;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin: 1.5rem 0 0.6rem 0;
        border-bottom: 1px solid {th["card_border"]};
        padding-bottom: 0.4rem;
    }}

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {{
        background-color: {th["sidebar_bg"]} !important;
    }}
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4 {{
        color: {th["text"]} !important;
    }}
    [data-testid="stSidebar"] .stCaption,
    [data-testid="stSidebar"] .stCaption p,
    [data-testid="stSidebar"] small {{
        color: {th["text_muted"]} !important;
    }}
    [data-testid="stSidebar"] hr {{
        border-color: {th["card_border"]} !important;
    }}
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] select,
    [data-testid="stSidebar"] textarea {{
        background-color: {th["sidebar_input_bg"]} !important;
        border-color: {th["sidebar_input_border"]} !important;
        color: {th["text"]} !important;
    }}

    /* ── Sidebar expanders ── */
    [data-testid="stSidebar"] [data-testid="stExpander"] {{
        border: 1px solid {th["card_border"]} !important;
        border-radius: 8px;
        margin-bottom: 0.5rem;
        background-color: {th["sidebar_input_bg"]};
    }}
    [data-testid="stSidebar"] [data-testid="stExpander"] summary,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary span {{
        color: {th["text"]} !important;
        font-weight: 600;
    }}

    /* ── Sidebar download buttons ── */
    [data-testid="stSidebar"] .stDownloadButton > button {{
        background-color: {th["btn_bg"]} !important;
        border: none !important;
        border-radius: 10px !important;
        white-space: nowrap !important;
    }}
    [data-testid="stSidebar"] .stDownloadButton > button,
    [data-testid="stSidebar"] .stDownloadButton > button p,
    [data-testid="stSidebar"] .stDownloadButton > button span {{
        color: {th["btn_text"]} !important;
    }}
    [data-testid="stSidebar"] .stDownloadButton > button:hover {{
        background-color: {th["btn_hover"]} !important;
    }}

    /* ── Sidebar buttons ── */
    [data-testid="stSidebar"] .stButton > button {{
        background-color: {th["btn_bg"]} !important;
        border-color: {th["btn_bg"]} !important;
    }}
    [data-testid="stSidebar"] .stButton > button p,
    [data-testid="stSidebar"] .stButton > button span,
    [data-testid="stSidebar"] .stButton > button div {{
        color: {th["btn_text"]} !important;
    }}
    [data-testid="stSidebar"] .stButton > button:hover {{
        background-color: {th["btn_hover"]} !important;
        border-color: {th["btn_hover"]} !important;
    }}

    /* ── File uploader ── */
    [data-testid="stFileUploaderDropzone"] * {{
        color: #FFFFFF !important;
    }}

    /* ── Tabs ── */
    div[data-testid="stTabs"] button {{
        font-size: 0.95rem;
        color: {th["text_secondary"]} !important;
    }}
    div[data-testid="stTabs"] button[aria-selected="true"] {{
        color: {th["text"]} !important;
        border-bottom-color: {th["accent"]} !important;
    }}

    /* ── Streamlit widgets: sliders, labels ── */
    .stSlider label, .stSlider span,
    .stSelectbox label, .stMultiSelect label,
    .stRadio label, .stCheckbox label,
    .stTextInput label, .stNumberInput label {{
        color: {th["text"]} !important;
    }}
    .stSlider [data-testid="stTickBarMin"],
    .stSlider [data-testid="stTickBarMax"],
    .stSlider [data-testid="stThumbValue"] {{
        color: {th["text"]} !important;
    }}

    /* ── Main area buttons ── */
    .stButton > button {{
        color: {th["btn_text"]} !important;
        border-color: {th["card_border"]} !important;
        background-color: {th["btn_bg"]} !important;
    }}
    .stButton > button p,
    .stButton > button span,
    .stButton > button div {{
        color: {th["btn_text"]} !important;
    }}
    .stButton > button:hover {{
        background-color: {th["btn_hover"]} !important;
        border-color: {th["accent"]} !important;
    }}

    /* ── Download button ── */
    .stDownloadButton > button {{
        color: {th["btn_text"]} !important;
        background-color: {th["btn_bg"]} !important;
        border-color: {th["card_border"]} !important;
        white-space: nowrap;
    }}
    .stDownloadButton > button p,
    .stDownloadButton > button span,
    .stDownloadButton > button div {{
        color: {th["btn_text"]} !important;
    }}

    /* ── Captions ── */
    .stCaption, [data-testid="stCaptionContainer"] {{
        color: {th["text_muted"]} !important;
    }}
    .stCaption p, [data-testid="stCaptionContainer"] p {{
        color: {th["text_muted"]} !important;
    }}

    /* ── Plotly chart card ── */
    [data-testid="stPlotlyChart"] {{
        background-color: {th["card_bg"]};
        border: 1px solid {th["card_border"]};
        border-radius: 12px;
        box-shadow: {th["shadow"]};
        padding: 1rem 1.2rem;
    }}

    /* ── Styled HTML tables ── */
    .table-card {{
        background: {th["card_bg"]};
        border: 1px solid {th["card_border"]};
        border-radius: 12px;
        overflow-x: auto;
        box-shadow: {th["shadow"]};
        margin-bottom: 1rem;
        padding: 0.25rem;
    }}
    .styled-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 0.85rem;
    }}
    .styled-table thead th {{
        background: {th["table_header_bg"]};
        color: {th["text"]} !important;
        padding: 0.65rem 0.9rem;
        text-align: left;
        font-weight: 600;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        border-bottom: 1px solid {th["card_border"]};
    }}
    .styled-table tbody td {{
        padding: 0.55rem 0.9rem;
        color: {th["text_secondary"]};
        border-bottom: 1px solid {th["card_border"]};
    }}
    .styled-table tbody tr:nth-child(odd) {{
        background: {th["table_row"]};
    }}
    .styled-table tbody tr:nth-child(even) {{
        background: {th["table_row_alt"]};
    }}
    .styled-table tbody tr:hover {{
        background: {th["card_border"]};
    }}

    /* ── Expander ── */
    .streamlit-expanderHeader {{
        color: {th["text"]} !important;
    }}
    [data-testid="stExpander"] summary span {{
        color: {th["text"]} !important;
    }}

    /* ── Markdown links ── */
    .stApp a {{
        color: {th["accent_secondary"]} !important;
    }}

    /* ── Radio widget text ── */
    .stRadio div[role="radiogroup"] label p,
    .stRadio div[role="radiogroup"] label span {{
        color: {th["text"]} !important;
    }}
</style>""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers: render_table, themed_layout
# ---------------------------------------------------------------------------
def render_table(df, max_rows=None):
    if max_rows is not None:
        display_df = df.head(max_rows)
    else:
        display_df = df
    html = '<div class="table-card"><table class="styled-table"><thead><tr>'
    for col in display_df.columns:
        html += f"<th>{col}</th>"
    html += "</tr></thead><tbody>"
    for _, row in display_df.iterrows():
        html += "<tr>"
        for val in row:
            cell = str(val) if pd.notna(val) else ""
            html += f"<td>{cell}</td>"
        html += "</tr>"
    html += "</tbody></table>"
    if max_rows is not None and len(df) > max_rows:
        th = t()
        html += f'<div style="text-align:center;padding:8px;color:{th["text_muted"]};font-size:0.82rem;">Showing {max_rows} of {len(df)} rows</div>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def themed_layout(**kwargs):
    th = t()
    base = dict(
        template="none",
        title="",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, -apple-system, sans-serif", color=th["chart_text"], size=13),
        title_font=dict(color=th["text"], size=16),
        xaxis=dict(gridcolor=th["chart_grid"], zerolinecolor=th["chart_grid"],
                   tickfont=dict(color=th["chart_text"]), title_font=dict(color=th["chart_text"])),
        yaxis=dict(gridcolor=th["chart_grid"], zerolinecolor=th["chart_grid"],
                   tickfont=dict(color=th["chart_text"]), title_font=dict(color=th["chart_text"])),
        legend=dict(font=dict(color=th["chart_text"])),
        margin=dict(t=40, b=70, l=110, r=40),
    )
    base.update(kwargs)
    return base


# ---------------------------------------------------------------------------
# Helper: XIRR
# ---------------------------------------------------------------------------
def xirr(dates, amounts):
    """Compute XIRR given lists of dates and amounts (negative=outflow)."""
    if not dates or len(dates) < 2:
        return None
    dates = [d if isinstance(d, date) else d.date() for d in dates]
    d0 = min(dates)
    day_fracs = [(d - d0).days / 365.25 for d in dates]

    def npv(rate):
        return sum(a / (1 + rate) ** t for a, t in zip(amounts, day_fracs))

    try:
        return brentq(npv, -0.5, 10.0, maxiter=500)
    except (ValueError, RuntimeError):
        try:
            return brentq(npv, -0.99, 50.0, maxiter=1000)
        except Exception:
            return None

# ---------------------------------------------------------------------------
# Sample Fund Data: Apex Ventures Fund I
# ---------------------------------------------------------------------------
@st.cache_data
def build_sample_data():
    fund_size = 5_000_000
    fund_name = "Apex Ventures Fund I"
    inception = date(2022, 1, 15)

    companies = pd.DataFrame([
        # Active investments
        dict(company="Ledgerlink", sector="Fintech", stage="Seed",
             status="Active", investment_date=date(2022, 3, 10),
             invested_amount=600_000, current_nav=1_080_000,
             exit_date=None, exit_proceeds=0,
             followon_date=date(2023, 6, 15), followon_amount=200_000),
        dict(company="MedScribe AI", sector="Healthtech", stage="Pre-Seed",
             status="Active", investment_date=date(2023, 1, 20),
             invested_amount=400_000, current_nav=640_000,
             exit_date=None, exit_proceeds=0,
             followon_date=None, followon_amount=0),
        dict(company="NimbusOps", sector="SaaS / DevTools", stage="Seed",
             status="Active", investment_date=date(2024, 2, 5),
             invested_amount=500_000, current_nav=550_000,
             exit_date=None, exit_proceeds=0,
             followon_date=None, followon_amount=0),

        # Exited — great (4x)
        dict(company="Paymento", sector="Fintech", stage="Seed",
             status="Exited", investment_date=date(2022, 6, 1),
             invested_amount=700_000, current_nav=0,
             exit_date=date(2025, 3, 1), exit_proceeds=2_800_000,
             followon_date=date(2023, 3, 1), followon_amount=300_000),
        # Exited — decent (2x)
        dict(company="ShelfSpace", sector="Marketplace", stage="Series A",
             status="Exited", investment_date=date(2022, 9, 15),
             invested_amount=500_000, current_nav=0,
             exit_date=date(2024, 12, 1), exit_proceeds=1_000_000,
             followon_date=None, followon_amount=0),
        # Exited — break-even (1x)
        dict(company="GreenRoute", sector="Logistics / Climate", stage="Seed",
             status="Exited", investment_date=date(2023, 4, 10),
             invested_amount=350_000, current_nav=0,
             exit_date=date(2025, 1, 15), exit_proceeds=350_000,
             followon_date=None, followon_amount=0),

        # Written off
        dict(company="VibeCheck", sector="Consumer / Social", stage="Pre-Seed",
             status="Written Off", investment_date=date(2022, 11, 1),
             invested_amount=300_000, current_nav=0,
             exit_date=date(2024, 6, 1), exit_proceeds=0,
             followon_date=None, followon_amount=0),
        dict(company="FieldPulse", sector="Agtech", stage="Seed",
             status="Written Off", investment_date=date(2024, 5, 20),
             invested_amount=450_000, current_nav=0,
             exit_date=date(2025, 11, 1), exit_proceeds=0,
             followon_date=None, followon_amount=0),
    ])

    # Total invested per company = invested_amount + followon_amount
    companies["total_invested"] = companies["invested_amount"] + companies["followon_amount"]
    # Current value: NAV for active, exit_proceeds for exited/written-off
    companies["current_value"] = companies.apply(
        lambda r: r["current_nav"] if r["status"] == "Active" else r["exit_proceeds"], axis=1
    )
    companies["moic"] = (companies["current_value"] / companies["total_invested"]).round(2)
    companies["vintage"] = companies["investment_date"].apply(lambda d: d.year)

    # Build cashflow ledger (fund-level: negative=call, positive=distribution)
    cashflows = []
    for _, r in companies.iterrows():
        # Initial investment (capital call)
        cashflows.append(dict(
            date=r["investment_date"], amount=-r["invested_amount"],
            type="call", company=r["company"],
            description=f"Initial investment in {r['company']}"
        ))
        # Follow-on
        if r["followon_amount"] > 0 and r["followon_date"] is not None:
            cashflows.append(dict(
                date=r["followon_date"], amount=-r["followon_amount"],
                type="call", company=r["company"],
                description=f"Follow-on in {r['company']}"
            ))
        # Exit distribution
        if r["exit_proceeds"] > 0 and r["exit_date"] is not None:
            cashflows.append(dict(
                date=r["exit_date"], amount=r["exit_proceeds"],
                type="distribution", company=r["company"],
                description=f"Exit proceeds from {r['company']}"
            ))

    cashflows = pd.DataFrame(cashflows).sort_values("date").reset_index(drop=True)

    # Management fees (quarterly, 2% annual on committed)
    fee_dates = pd.date_range(start="2022-03-31", end="2026-03-31", freq="QE")
    for fd in fee_dates:
        cashflows = pd.concat([cashflows, pd.DataFrame([dict(
            date=fd.date(), amount=-fund_size * 0.02 / 4,
            type="fee", company="Fund",
            description=f"Management fee Q{fd.quarter} {fd.year}"
        )])], ignore_index=True)

    cashflows = cashflows.sort_values("date").reset_index(drop=True)

    return fund_name, fund_size, inception, companies, cashflows


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
fund_name, fund_size, inception, companies, cashflows = build_sample_data()

# Derived fund-level metrics
total_invested = companies["total_invested"].sum()
total_called = -cashflows[cashflows["amount"] < 0]["amount"].sum()  # includes fees
total_distributed = cashflows[cashflows["amount"] > 0]["amount"].sum()
nav = companies[companies["status"] == "Active"]["current_nav"].sum()
tvpi = round((total_distributed + nav) / total_invested, 2)
dpi = round(total_distributed / total_invested, 2)
rvpi = round(nav / total_invested, 2)

# Fund IRR (investment cashflows only, NAV as terminal)
irr_dates = list(cashflows[cashflows["type"].isin(["call", "distribution"])]["date"])
irr_amounts = list(cashflows[cashflows["type"].isin(["call", "distribution"])]["amount"])
# Add NAV as terminal positive cashflow
today = date(2026, 4, 1)
irr_dates.append(today)
irr_amounts.append(nav)
net_irr = xirr(irr_dates, irr_amounts)

# ---------------------------------------------------------------------------
# Inject CSS + Header
# ---------------------------------------------------------------------------
inject_css()
th = t()

st.markdown(
    f'<div class="main-header">'
    f'<h1>{fund_name}</h1>'
    f'<p>${fund_size/1e6:.0f}M Seed-Stage VC Fund  |  Inception {inception.strftime("%b %Y")}  |  As of {today.strftime("%b %d, %Y")}</p>'
    f'</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_dash, tab_port, tab_perf, tab_scenario = st.tabs([
    "Fund Dashboard", "Portfolio", "Performance", "Scenarios"
])

# ============================= FUND DASHBOARD ==============================
with tab_dash:
    # KPI row
    def kpi_html(label, value, css_class=""):
        return f"""<div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value {css_class}">{value}</div>
        </div>"""

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(kpi_html("Total Committed", f"${fund_size/1e6:.1f}M"), unsafe_allow_html=True)
    k2.markdown(kpi_html("Called Capital", f"${total_called/1e6:.2f}M"), unsafe_allow_html=True)
    k3.markdown(kpi_html("Distributed", f"${total_distributed/1e6:.2f}M", "green"), unsafe_allow_html=True)
    k4.markdown(kpi_html("NAV (Unrealized)", f"${nav/1e6:.2f}M"), unsafe_allow_html=True)

    k5, k6, k7, k8 = st.columns(4)
    tvpi_cls = "green" if tvpi >= 1 else "red"
    k5.markdown(kpi_html("TVPI", f"{tvpi:.2f}x", tvpi_cls), unsafe_allow_html=True)
    k6.markdown(kpi_html("DPI", f"{dpi:.2f}x", "green" if dpi >= 1 else ""), unsafe_allow_html=True)
    k7.markdown(kpi_html("RVPI", f"{rvpi:.2f}x"), unsafe_allow_html=True)
    irr_str = f"{net_irr*100:.1f}%" if net_irr is not None else "N/A"
    irr_cls = "green" if net_irr and net_irr > 0 else ("red" if net_irr and net_irr < 0 else "")
    k8.markdown(kpi_html("Net IRR", irr_str, irr_cls), unsafe_allow_html=True)

    st.markdown('<div class="section-header">J-Curve — Cumulative Net Cash Flow</div>', unsafe_allow_html=True)

    # J-curve
    cf_sorted = cashflows[cashflows["type"].isin(["call", "distribution"])].copy()
    cf_sorted = cf_sorted.sort_values("date")
    cf_sorted["cum_net"] = cf_sorted["amount"].cumsum()
    # Append today's NAV
    jcurve = pd.concat([
        cf_sorted[["date", "cum_net"]],
        pd.DataFrame([{"date": today, "cum_net": cf_sorted["amount"].sum() + nav}])
    ]).reset_index(drop=True)
    jcurve["date"] = pd.to_datetime(jcurve["date"])

    fig_j = go.Figure()
    fig_j.add_trace(go.Scatter(
        x=jcurve["date"], y=jcurve["cum_net"],
        mode="lines", fill="tozeroy",
        line=dict(color=th["success"], width=2),
        fillcolor=f"rgba({','.join(str(int(th['success'].lstrip('#')[i:i+2], 16)) for i in (0,2,4))},0.15)",
        name="Cumulative Net CF"
    ))
    fig_j.add_hline(y=0, line_dash="dot", line_color=th["text_muted"])
    fig_j.update_layout(**themed_layout(
        height=340, yaxis_tickprefix="$", yaxis_tickformat=",.0f",
        xaxis_title="", yaxis_title="Cumulative Net Cash Flow",
        showlegend=False,
        margin=dict(l=110, r=40, t=30, b=70),
    ))
    st.plotly_chart(fig_j, use_container_width=True)

    # Capital deployment timeline
    st.markdown('<div class="section-header">Capital Deployment Timeline</div>', unsafe_allow_html=True)

    calls_only = cashflows[cashflows["type"] == "call"].copy()
    calls_only["quarter"] = pd.to_datetime(calls_only["date"]).dt.to_period("Q").astype(str)
    calls_only["abs_amount"] = -calls_only["amount"]
    deploy = calls_only.groupby(["quarter", "company"])["abs_amount"].sum().reset_index()

    fig_deploy = px.area(
        deploy, x="quarter", y="abs_amount", color="company",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig_deploy.update_layout(**themed_layout(
        height=320, yaxis_tickprefix="$", yaxis_tickformat=",.0f",
        xaxis_title="", yaxis_title="Capital Called",
        legend=dict(orientation="h", y=-0.25, font=dict(color=th["chart_text"])),
        margin=dict(l=110, r=40, t=30, b=70),
    ))
    st.plotly_chart(fig_deploy, use_container_width=True)

    # Waterfall
    st.markdown('<div class="section-header">Fund Cash Flow Waterfall</div>', unsafe_allow_html=True)

    wf_items = ["Committed", "Called (Inv.)", "Mgmt Fees", "Distributions", "Unrealized NAV", "Total Value"]
    inv_calls = -cashflows[cashflows["type"] == "call"]["amount"].sum()
    fee_calls = -cashflows[cashflows["type"] == "fee"]["amount"].sum()
    wf_values = [fund_size, -inv_calls, -fee_calls, total_distributed, nav, 0]
    # Total value = distributed + nav
    total_val = total_distributed + nav

    fig_wf = go.Figure(go.Waterfall(
        x=wf_items,
        y=[fund_size, -inv_calls, -fee_calls, total_distributed, nav, total_val],
        measure=["absolute", "relative", "relative", "relative", "relative", "total"],
        connector_line_color=th["card_border"],
        increasing_marker_color=th["success"],
        decreasing_marker_color=th["danger"],
        totals_marker_color=th["accent"],
        textposition="outside",
        text=[f"${v/1e6:.2f}M" for v in [fund_size, inv_calls, fee_calls, total_distributed, nav, total_val]],
    ))
    fig_wf.update_layout(**themed_layout(
        height=420, yaxis_tickprefix="$", yaxis_tickformat=",.0f",
        showlegend=False,
        margin=dict(l=110, r=40, t=30, b=80),
    ))
    st.plotly_chart(fig_wf, use_container_width=True)


# ================================ PORTFOLIO ================================
with tab_port:
    st.markdown('<div class="section-header">Portfolio Companies</div>', unsafe_allow_html=True)

    for i in range(0, len(companies), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            idx = i + j
            if idx >= len(companies):
                break
            r = companies.iloc[idx]
            badge_cls = {
                "Active": "badge-active",
                "Exited": "badge-exited",
                "Written Off": "badge-writtenoff",
            }.get(r["status"], "")
            moic_color = th["success"] if r["moic"] >= 1 else th["danger"]
            value_display = r["current_value"]
            col.markdown(f"""
            <div class="company-card">
                <h4>{r['company']} <span class="badge {badge_cls}">{r['status']}</span></h4>
                <div class="meta">{r['sector']}  &middot;  {r['stage']}  &middot;  {r['investment_date'].strftime('%b %Y')}</div>
                <div style="display:flex; justify-content:space-between; margin-top:0.8rem;">
                    <div>
                        <div style="color:{th['text_secondary']};font-size:0.72rem;text-transform:uppercase;">Invested</div>
                        <div style="color:{th['text']};font-size:1.1rem;font-weight:600;">${r['total_invested']:,.0f}</div>
                    </div>
                    <div>
                        <div style="color:{th['text_secondary']};font-size:0.72rem;text-transform:uppercase;">Current Value</div>
                        <div style="color:{th['text']};font-size:1.1rem;font-weight:600;">${value_display:,.0f}</div>
                    </div>
                    <div>
                        <div style="color:{th['text_secondary']};font-size:0.72rem;text-transform:uppercase;">MOIC</div>
                        <div style="color:{moic_color};font-size:1.1rem;font-weight:700;">{r['moic']:.2f}x</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Charts row
    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="section-header">Sector Breakdown</div>', unsafe_allow_html=True)
        sector_data = companies.groupby("sector")["total_invested"].sum().reset_index()
        fig_sec = px.pie(
            sector_data, names="sector", values="total_invested", hole=0.5,
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_sec.update_layout(**themed_layout(
            margin=dict(l=20, r=20, t=20, b=20), height=320,
            legend=dict(orientation="h", y=-0.15, font=dict(color=th["chart_text"])),
        ))
        fig_sec.update_traces(textinfo="label+percent", textposition="inside",
                              textfont=dict(color=th["chart_text"]))
        st.plotly_chart(fig_sec, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Stage Breakdown</div>', unsafe_allow_html=True)
        stage_data = companies.groupby("stage")["total_invested"].sum().sort_values(ascending=True).reset_index()
        fig_stage = px.bar(
            stage_data, x="total_invested", y="stage", orientation="h",
            color_discrete_sequence=[th["accent_secondary"]],
        )
        fig_stage.update_layout(**themed_layout(
            margin=dict(l=80, r=40, t=30, b=40), height=320,
            xaxis_tickprefix="$", xaxis_tickformat=",.0f",
            xaxis_title="", yaxis_title="", showlegend=False,
        ))
        st.plotly_chart(fig_stage, use_container_width=True)

    # Investment size distribution
    st.markdown('<div class="section-header">Investment Size Distribution</div>', unsafe_allow_html=True)
    fig_size = px.histogram(
        companies, x="total_invested", nbins=6,
        color_discrete_sequence=[th["accent"]],
        labels={"total_invested": "Total Invested ($)"},
    )
    fig_size.update_layout(**themed_layout(
        margin=dict(l=110, r=40, t=30, b=70), height=280,
        xaxis_tickprefix="$", xaxis_tickformat=",.0f",
        yaxis_title="# Companies", showlegend=False,
    ))
    st.plotly_chart(fig_size, use_container_width=True)


# =============================== PERFORMANCE ==============================
with tab_perf:
    # MOIC per company
    st.markdown('<div class="section-header">Return Distribution (MOIC by Company)</div>', unsafe_allow_html=True)

    comp_sorted = companies.sort_values("moic", ascending=True)
    colors = [th["success"] if m >= 1 else th["danger"] for m in comp_sorted["moic"]]

    fig_moic = go.Figure(go.Bar(
        x=comp_sorted["moic"], y=comp_sorted["company"],
        orientation="h", marker_color=colors,
        text=[f"{m:.2f}x" for m in comp_sorted["moic"]],
        textposition="outside",
        textfont=dict(color=th["chart_text"]),
    ))
    fig_moic.add_vline(x=1, line_dash="dot", line_color=th["accent"], annotation_text="1.0x",
                       annotation_font_color=th["chart_text"])
    fig_moic.update_layout(**themed_layout(
        margin=dict(l=110, r=70, t=30, b=50), height=360,
        xaxis_title="MOIC", yaxis_title="", showlegend=False,
    ))
    st.plotly_chart(fig_moic, use_container_width=True)

    # Vintage year comparison
    st.markdown('<div class="section-header">Vintage Year Comparison</div>', unsafe_allow_html=True)

    vintage_stats = companies.groupby("vintage").agg(
        companies_count=("company", "count"),
        total_invested=("total_invested", "sum"),
        total_value=("current_value", "sum"),
    ).reset_index()
    vintage_stats["tvpi"] = (vintage_stats["total_value"] / vintage_stats["total_invested"]).round(2)

    # Compute per-vintage IRR
    vintage_irrs = []
    for v in vintage_stats["vintage"]:
        v_companies = companies[companies["vintage"] == v]["company"].tolist()
        v_cf = cashflows[
            (cashflows["company"].isin(v_companies)) &
            (cashflows["type"].isin(["call", "distribution"]))
        ].copy()
        v_dates = list(v_cf["date"])
        v_amounts = list(v_cf["amount"])
        # Terminal NAV for active companies in this vintage
        v_nav = companies[(companies["vintage"] == v) & (companies["status"] == "Active")]["current_nav"].sum()
        if v_nav > 0:
            v_dates.append(today)
            v_amounts.append(v_nav)
        v_irr = xirr(v_dates, v_amounts)
        vintage_irrs.append(f"{v_irr*100:.1f}%" if v_irr is not None else "N/A")

    vintage_stats["irr"] = vintage_irrs
    vintage_stats.columns = ["Vintage", "# Companies", "Total Invested", "Total Value", "TVPI", "IRR"]
    vintage_stats["Total Invested"] = vintage_stats["Total Invested"].apply(lambda x: f"${x:,.0f}")
    vintage_stats["Total Value"] = vintage_stats["Total Value"].apply(lambda x: f"${x:,.0f}")
    vintage_stats["TVPI"] = vintage_stats["TVPI"].apply(lambda x: f"{x:.2f}x")

    render_table(vintage_stats)

    # PME Benchmark
    st.markdown('<div class="section-header">PME Benchmark vs S&P 500</div>', unsafe_allow_html=True)

    # Synthetic S&P 500 growth (~10% annualized from fund inception)
    months = pd.date_range(start=inception, end=today, freq="ME")
    sp_vals = [1.0]
    np.random.seed(42)
    for i in range(1, len(months)):
        monthly_r = 0.10 / 12 + np.random.normal(0, 0.035)
        sp_vals.append(sp_vals[-1] * (1 + monthly_r))
    sp_index = pd.DataFrame({"date": months[:len(sp_vals)], "sp500": sp_vals})

    # Compute PME: invest same cashflows into S&P, compare terminal value
    # Simplified KS-PME
    inv_cf = cashflows[cashflows["type"].isin(["call", "distribution"])].copy()
    inv_cf["date"] = pd.to_datetime(inv_cf["date"])
    sp_index["date"] = pd.to_datetime(sp_index["date"])

    # For each cashflow, find the closest S&P index value
    def get_sp_value(d):
        d = pd.Timestamp(d)
        idx = sp_index["date"].searchsorted(d)
        idx = min(idx, len(sp_index) - 1)
        return sp_index.iloc[idx]["sp500"]

    sp_terminal = sp_index.iloc[-1]["sp500"]
    pme_value = 0.0
    for _, row in inv_cf.iterrows():
        sp_at_cf = get_sp_value(row["date"])
        growth_factor = sp_terminal / sp_at_cf if sp_at_cf > 0 else 1.0
        pme_value += row["amount"] * growth_factor

    # Fund terminal = distributed + NAV (from fund perspective)
    fund_terminal = total_distributed + nav
    # PME invested = what if you put all the calls into S&P
    calls_in_sp = 0.0
    for _, row in inv_cf[inv_cf["amount"] < 0].iterrows():
        sp_at_cf = get_sp_value(row["date"])
        growth_factor = sp_terminal / sp_at_cf if sp_at_cf > 0 else 1.0
        calls_in_sp += abs(row["amount"]) * growth_factor

    # Chart: fund cumulative value vs S&P equivalent over time
    # Build monthly fund value series
    fund_monthly = []
    for m in months:
        m_date = m.date()
        # Cumulative distributions up to m
        dist_to_m = cashflows[
            (cashflows["type"] == "distribution") &
            (pd.to_datetime(cashflows["date"]).dt.date <= m_date)
        ]["amount"].sum()
        # For NAV, scale active positions linearly from cost to current
        active = companies[companies["status"] == "Active"]
        nav_at_m = 0
        for _, a in active.iterrows():
            inv_d = a["investment_date"]
            if m_date >= inv_d:
                # Linear interpolation from invested to current_nav
                days_held = (today - inv_d).days
                days_to_m = (m_date - inv_d).days
                frac = min(days_to_m / max(days_held, 1), 1.0)
                nav_at_m += a["total_invested"] + (a["current_nav"] - a["total_invested"]) * frac
        # Exited before m_date: value = 0 (already in distributions)
        # Written off before m_date: value = 0
        fund_monthly.append(dist_to_m + nav_at_m)

    fund_series = pd.DataFrame({
        "date": months[:len(fund_monthly)],
        "Fund Value": fund_monthly,
    })

    # S&P equivalent: deploy same calls into index
    sp_equiv_monthly = []
    for m in months:
        m_date = m.date()
        sp_at_m = get_sp_value(m_date)
        equiv = 0.0
        for _, row in inv_cf[inv_cf["amount"] < 0].iterrows():
            cf_date = pd.Timestamp(row["date"]).date()
            if cf_date <= m_date:
                sp_at_cf = get_sp_value(cf_date)
                growth = sp_at_m / sp_at_cf if sp_at_cf > 0 else 1.0
                equiv += abs(row["amount"]) * growth
        sp_equiv_monthly.append(equiv)

    fund_series["S&P 500 Equivalent"] = sp_equiv_monthly[:len(fund_series)]

    fig_pme = go.Figure()
    fig_pme.add_trace(go.Scatter(
        x=fund_series["date"], y=fund_series["Fund Value"],
        mode="lines", name="Fund (Dist + NAV)",
        line=dict(color=th["success"], width=2.5),
    ))
    fig_pme.add_trace(go.Scatter(
        x=fund_series["date"], y=fund_series["S&P 500 Equivalent"],
        mode="lines", name="S&P 500 PME",
        line=dict(color=th["danger"], width=2, dash="dash"),
    ))
    fig_pme.update_layout(**themed_layout(
        height=360,
        yaxis_tickprefix="$", yaxis_tickformat=",.0f",
        xaxis_title="", yaxis_title="Value ($)",
        legend=dict(orientation="h", y=-0.18, font=dict(color=th["chart_text"])),
        margin=dict(l=110, r=40, t=30, b=70),
    ))
    st.plotly_chart(fig_pme, use_container_width=True)

    pme_ratio = round(fund_terminal / calls_in_sp, 2) if calls_in_sp > 0 else 0
    pme_color = "green" if pme_ratio > 1 else "red"
    st.markdown(
        f'<div class="kpi-card" style="max-width:320px;">'
        f'<div class="kpi-label">KS-PME Ratio (vs S&P 500)</div>'
        f'<div class="kpi-value {pme_color}">{pme_ratio:.2f}x</div>'
        f'<div style="color:{th["text_secondary"]};font-size:0.75rem;margin-top:0.3rem;">'
        f'{"Outperformed" if pme_ratio > 1 else "Underperformed"} public markets</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


# =============================== SCENARIOS ================================
with tab_scenario:
    st.markdown('<div class="section-header">Exit Scenario Modeling</div>', unsafe_allow_html=True)
    st.caption("Adjust exit multiples for each active portfolio company and see real-time impact on fund returns.")

    active = companies[companies["status"] == "Active"].copy()

    # Preset buttons
    bc1, bc2, bc3, bc4 = st.columns(4)
    preset = None
    if bc1.button("Bull Case", use_container_width=True):
        preset = "bull"
    if bc2.button("Base Case", use_container_width=True):
        preset = "base"
    if bc3.button("Bear Case", use_container_width=True):
        preset = "bear"
    if bc4.button("Reset to Current", use_container_width=True):
        preset = "current"

    preset_values = {
        "bull": {"Ledgerlink": 5.0, "MedScribe AI": 4.0, "NimbusOps": 3.5},
        "base": {"Ledgerlink": 2.5, "MedScribe AI": 2.0, "NimbusOps": 1.5},
        "bear": {"Ledgerlink": 1.0, "MedScribe AI": 0.5, "NimbusOps": 0.3},
        "current": {
            "Ledgerlink": round(1080000 / 800000, 2),
            "MedScribe AI": round(640000 / 400000, 2),
            "NimbusOps": round(550000 / 500000, 2),
        },
    }

    # Sliders
    scenario_multiples = {}
    slider_cols = st.columns(len(active))
    for i, (_, row) in enumerate(active.iterrows()):
        with slider_cols[i]:
            default_moic = row["moic"]
            if preset and row["company"] in preset_values.get(preset, {}):
                default_moic = preset_values[preset][row["company"]]
            # Use session state to handle presets
            key = f"slider_{row['company']}"
            if preset:
                st.session_state[key] = default_moic
            val = st.slider(
                row["company"],
                min_value=0.0, max_value=8.0, step=0.1,
                value=st.session_state.get(key, default_moic),
                key=key,
                format="%.1fx",
            )
            scenario_multiples[row["company"]] = val
            st.caption(f"Invested: ${row['total_invested']:,.0f}")

    # Compute scenario fund metrics
    scenario_nav = sum(
        active.loc[active["company"] == co, "total_invested"].values[0] * mult
        for co, mult in scenario_multiples.items()
    )
    scenario_tvpi = round((total_distributed + scenario_nav) / total_invested, 2)
    scenario_dpi = dpi  # exits unchanged
    scenario_rvpi = round(scenario_nav / total_invested, 2)

    # Scenario IRR
    s_dates = list(cashflows[cashflows["type"].isin(["call", "distribution"])]["date"])
    s_amounts = list(cashflows[cashflows["type"].isin(["call", "distribution"])]["amount"])
    s_dates.append(today)
    s_amounts.append(scenario_nav)
    scenario_irr = xirr(s_dates, s_amounts)

    st.markdown('<div class="section-header">Scenario Impact</div>', unsafe_allow_html=True)

    s1, s2, s3, s4 = st.columns(4)
    s1.markdown(kpi_html("Scenario NAV", f"${scenario_nav/1e6:.2f}M"), unsafe_allow_html=True)
    s_tvpi_cls = "green" if scenario_tvpi >= 1 else "red"
    s2.markdown(kpi_html("Scenario TVPI", f"{scenario_tvpi:.2f}x", s_tvpi_cls), unsafe_allow_html=True)
    s3.markdown(kpi_html("Scenario RVPI", f"{scenario_rvpi:.2f}x"), unsafe_allow_html=True)
    s_irr_str = f"{scenario_irr*100:.1f}%" if scenario_irr else "N/A"
    s_irr_cls = "green" if scenario_irr and scenario_irr > 0 else "red"
    s4.markdown(kpi_html("Scenario IRR", s_irr_str, s_irr_cls), unsafe_allow_html=True)

    # Comparison bar: current vs scenario
    st.markdown("")
    comp_df = pd.DataFrame({
        "Metric": ["TVPI", "TVPI", "IRR (%)", "IRR (%)"],
        "Scenario": ["Current", "Adjusted", "Current", "Adjusted"],
        "Value": [
            tvpi,
            scenario_tvpi,
            (net_irr * 100) if net_irr else 0,
            (scenario_irr * 100) if scenario_irr else 0,
        ],
    })

    fig_comp = px.bar(
        comp_df, x="Metric", y="Value", color="Scenario", barmode="group",
        color_discrete_map={"Current": th["accent_secondary"], "Adjusted": th["accent"]},
        text_auto=".2f",
    )
    fig_comp.update_layout(**themed_layout(
        height=320,
        xaxis_title="", yaxis_title="",
        legend=dict(orientation="h", y=-0.2, font=dict(color=th["chart_text"])),
        margin=dict(l=110, r=40, t=30, b=70),
    ))
    st.plotly_chart(fig_comp, use_container_width=True)


# ---------------------------------------------------------------------------
# Sidebar: Theme + Export
# ---------------------------------------------------------------------------
with st.sidebar:
    with st.expander("Settings", expanded=True):
        st.radio(
            "Theme", ["dark", "light"],
            index=0 if st.session_state.theme == "dark" else 1,
            key="theme_radio",
            on_change=lambda: setattr(st.session_state, "theme", st.session_state.theme_radio),
            horizontal=True,
        )

    with st.expander("Export", expanded=True):
        if st.button("Download Excel Workbook", use_container_width=True):
            output = BytesIO()
            with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
                # Fund summary
                summary = pd.DataFrame({
                    "Metric": ["Fund Size", "Total Invested", "Called Capital",
                               "Distributed", "NAV", "TVPI", "DPI", "RVPI", "Net IRR"],
                    "Value": [f"${fund_size:,.0f}", f"${total_invested:,.0f}",
                              f"${total_called:,.0f}", f"${total_distributed:,.0f}",
                              f"${nav:,.0f}", f"{tvpi:.2f}x", f"{dpi:.2f}x",
                              f"{rvpi:.2f}x", irr_str],
                })
                summary.to_excel(writer, sheet_name="Fund Summary", index=False)

                # Portfolio detail
                export_cos = companies[["company", "sector", "stage", "status",
                                         "investment_date", "total_invested",
                                         "current_value", "moic", "vintage"]].copy()
                export_cos.to_excel(writer, sheet_name="Portfolio", index=False)

                # Cashflows
                cashflows.to_excel(writer, sheet_name="Cashflows", index=False)

            st.download_button(
                label="Save File",
                data=output.getvalue(),
                file_name=f"{fund_name.replace(' ', '_')}_Report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

    st.markdown("---")
    st.caption("Built by Juan Mendez")
    st.caption("Fund manager, financial modeler, Python developer")
