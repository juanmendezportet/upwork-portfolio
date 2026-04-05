import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import io

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="DCF Valuation Engine",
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
        "bg": "#0F1724",
        "bg_secondary": "#1A2332",
        "card_bg": "#1A2332",
        "card_border": "#2A3A4E",
        "text": "#FFFFFF",
        "text_secondary": "#B0BEC5",
        "text_muted": "#8899AA",
        "accent": "#FFD54F",
        "accent_secondary": "#C4A55A",
        "header_bg": "#1A2332",
        "table_header_bg": "#2A3A4E",
        "table_row_alt": "#1F2D3D",
        "table_row": "#1A2332",
        "kpi_border_accent": "#FFD54F",
        "sidebar_bg": "#0F1724",
        "sidebar_input_bg": "#1A2332",
        "sidebar_input_border": "#2A3A4E",
        "chart_text": "#FFFFFF",
        "chart_text_on_dark_bar": "#FFFFFF",
        "chart_grid": "rgba(255,255,255,0.06)",
        "chart_bar_primary": "#3B82F6",
        "chart_bar_secondary": "#FFD54F",
        "chart_bar_muted": "#64748B",
        "plotly_template": "plotly_dark",
        "shadow": "0 4px 24px rgba(0,0,0,0.3)",
        "tab_active": "#FFFFFF",
        "tab_inactive": "#64748B",
    },
    "light": {
        "bg": "#F8FAFC",
        "bg_secondary": "#F1F5F9",
        "card_bg": "#FFFFFF",
        "card_border": "#E2E8F0",
        "text": "#1E293B",
        "text_secondary": "#64748B",
        "text_muted": "#94A3B8",
        "accent": "#3B82F6",
        "accent_secondary": "#2563EB",
        "header_bg": "#FFFFFF",
        "table_header_bg": "#EFF6FF",
        "table_row_alt": "#F8FAFC",
        "table_row": "#FFFFFF",
        "kpi_border_accent": "#3B82F6",
        "sidebar_bg": "#FFFFFF",
        "sidebar_input_bg": "#F8FAFC",
        "sidebar_input_border": "#E2E8F0",
        "chart_text": "#0F172A",
        "chart_text_on_dark_bar": "#FFFFFF",
        "chart_grid": "rgba(0,0,0,0.08)",
        "chart_bar_primary": "#1E293B",
        "chart_bar_secondary": "#3B82F6",
        "chart_bar_muted": "#94A3B8",
        "plotly_template": "plotly_white",
        "shadow": "0 1px 3px rgba(0,0,0,0.08), 0 4px 16px rgba(0,0,0,0.04)",
        "tab_active": "#1E293B",
        "tab_inactive": "#94A3B8",
    },
}


def t():
    """Get current theme dict."""
    return THEMES[st.session_state.theme]


# ---------------------------------------------------------------------------
# Inject CSS based on theme
# ---------------------------------------------------------------------------
def inject_css():
    th = t()
    st.markdown(f"""
<style>
    /* ============================================================
       GLOBAL
       ============================================================ */
    .stApp {{
        background-color: {th['bg']};
    }}

    /* Main content text */
    .stApp .stMarkdown p,
    .stApp .stMarkdown li,
    .stApp .stMarkdown span {{
        color: {th['text']};
    }}

    /* ============================================================
       HEADER
       ============================================================ */
    .main-header {{
        background: {th['card_bg']};
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        border: 1px solid {th['card_border']};
        border-bottom: 3px solid {th['accent']};
        box-shadow: {th['shadow']};
    }}
    .main-header h1 {{
        color: {th['text']};
        font-size: 2rem;
        margin: 0;
        font-weight: 700;
        letter-spacing: -0.02em;
    }}
    .main-header p {{
        color: {th['text_secondary']};
        margin: 0.25rem 0 0 0;
        font-size: 0.95rem;
    }}

    /* ============================================================
       KPI CARDS
       ============================================================ */
    .kpi-card {{
        background: {th['card_bg']};
        border: 1px solid {th['card_border']};
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        text-align: center;
        box-shadow: {th['shadow']};
        border-left: 4px solid {th['kpi_border_accent']};
    }}
    .kpi-card .kpi-label {{
        color: {th['text_secondary']};
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        font-weight: 600;
        margin-bottom: 0.4rem;
    }}
    .kpi-card .kpi-value {{
        color: {th['text']};
        font-size: 1.5rem;
        font-weight: 700;
        line-height: 1.2;
    }}

    /* ============================================================
       SECTION HEADERS
       ============================================================ */
    .section-header {{
        color: {th['text']};
        font-size: 1.25rem;
        font-weight: 700;
        border-bottom: 2px solid {th['accent']};
        padding-bottom: 0.5rem;
        margin: 1.5rem 0 1rem 0;
    }}

    /* ============================================================
       CARD CONTAINERS
       ============================================================ */
    .card {{
        background: {th['card_bg']};
        border: 1px solid {th['card_border']};
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 1rem;
        box-shadow: {th['shadow']};
    }}
    /* Auto-card styling for Plotly charts */
    [data-testid="stPlotlyChart"] {{
        background: {th['card_bg']};
        border: 1px solid {th['card_border']};
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 1rem;
        box-shadow: {th['shadow']};
    }}

    /* ============================================================
       TABLES — styled via HTML
       ============================================================ */
    .styled-table {{
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        border-radius: 8px;
        overflow: hidden;
        font-size: 0.85rem;
        border: 1px solid {th['card_border']};
    }}
    .styled-table th {{
        background: {th['table_header_bg']};
        color: {th['text']};
        font-weight: 700;
        padding: 10px 14px;
        text-align: left;
        border-bottom: 2px solid {th['card_border']};
    }}
    .styled-table td {{
        padding: 9px 14px;
        color: {th['text']};
        border-bottom: 1px solid {th['card_border']};
    }}
    .styled-table tr:nth-child(even) td {{
        background: {th['table_row_alt']};
    }}
    .styled-table tr:nth-child(odd) td {{
        background: {th['table_row']};
    }}
    .styled-table tr:last-child td {{
        border-bottom: none;
    }}

    /* ============================================================
       TABS
       ============================================================ */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 2px;
        background: {th['card_bg']};
        border-radius: 10px;
        padding: 4px;
        border: 1px solid {th['card_border']};
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 8px;
        color: {th['tab_inactive']};
        font-weight: 500;
        padding: 8px 16px;
    }}
    .stTabs [aria-selected="true"] {{
        background: {th['accent']} !important;
        color: {"#1E293B" if st.session_state.theme == "dark" else "#FFFFFF"} !important;
        font-weight: 700;
    }}
    .stTabs [data-baseweb="tab-highlight"] {{
        display: none;
    }}
    .stTabs [data-baseweb="tab-border"] {{
        display: none;
    }}

    /* ============================================================
       SIDEBAR
       ============================================================ */
    section[data-testid="stSidebar"] {{
        background-color: {th['sidebar_bg']};
        border-right: 1px solid {th['card_border']};
    }}
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown li,
    section[data-testid="stSidebar"] .stMarkdown strong,
    section[data-testid="stSidebar"] .stMarkdown em,
    section[data-testid="stSidebar"] .stMarkdown span,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stSlider label,
    section[data-testid="stSidebar"] .stRadio label,
    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stNumberInput label,
    section[data-testid="stSidebar"] .stTextInput label,
    section[data-testid="stSidebar"] .stFileUploader label {{
        color: {th['text']} !important;
    }}
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h4,
    section[data-testid="stSidebar"] h5,
    section[data-testid="stSidebar"] h6 {{
        color: {th['text']} !important;
    }}
    section[data-testid="stSidebar"] .stSlider [data-testid="stTickBarMin"],
    section[data-testid="stSidebar"] .stSlider [data-testid="stTickBarMax"],
    section[data-testid="stSidebar"] .stSlider [data-testid="stThumbValue"],
    section[data-testid="stSidebar"] [data-testid="stTickBarMin"],
    section[data-testid="stSidebar"] [data-testid="stTickBarMax"],
    section[data-testid="stSidebar"] [data-testid="stThumbValue"] {{
        color: {th['text_secondary']} !important;
    }}
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label,
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label span,
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label p,
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] div {{
        color: {th['text']} !important;
    }}
    section[data-testid="stSidebar"] .streamlit-expanderHeader,
    section[data-testid="stSidebar"] [data-testid="stExpander"] summary,
    section[data-testid="stSidebar"] [data-testid="stExpander"] summary span,
    section[data-testid="stSidebar"] details summary {{
        color: {th['text']} !important;
        font-weight: 600;
    }}
    section[data-testid="stSidebar"] [data-testid="stExpander"] div[data-testid="stExpanderDetails"] {{
        color: {th['text']} !important;
    }}
    section[data-testid="stSidebar"] .stNumberInput input {{
        color: {th['text']} !important;
        background-color: {th['sidebar_input_bg']} !important;
        border-color: {th['sidebar_input_border']} !important;
    }}
    section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] {{
        color: {th['text']} !important;
        background-color: {th['sidebar_input_bg']} !important;
    }}
    section[data-testid="stSidebar"] .stFileUploader section {{
        color: {th['text']} !important;
    }}
    section[data-testid="stSidebar"] .stTextInput input {{
        color: {th['text']} !important;
        background-color: {th['sidebar_input_bg']} !important;
        border-color: {th['sidebar_input_border']} !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: {th['card_border']} !important;
    }}
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] div {{
        color: {th['text']};
    }}
    section[data-testid="stSidebar"] .stSlider > div > div > div {{
        color: {th['text']} !important;
    }}

    /* Theme toggle button */
    .theme-toggle {{
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 8px 16px;
        border-radius: 8px;
        background: {th['card_bg']};
        border: 1px solid {th['card_border']};
        margin-bottom: 12px;
        font-size: 0.85rem;
        color: {th['text']};
    }}

    /* Expander styling (main area) */
    .streamlit-expanderHeader {{
        font-weight: 600;
        color: {th['text']};
    }}

    /* Dataframe styling */
    .stDataFrame {{
        border-radius: 8px;
        overflow: hidden;
    }}

    /* Download button */
    .stDownloadButton > button {{
        background: {th['accent']};
        color: {"#1E293B" if st.session_state.theme == "dark" else "#FFFFFF"};
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 1.5rem;
    }}

    /* Hide streamlit branding */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    /* Spacing helper */
    .spacer {{
        margin-top: 1rem;
    }}
    .spacer-lg {{
        margin-top: 2rem;
    }}
</style>
""", unsafe_allow_html=True)


inject_css()


# ---------------------------------------------------------------------------
# Helper: render an HTML table (styled)
# ---------------------------------------------------------------------------
def render_table(df, card_wrap=True):
    """Render a pandas DataFrame as a styled HTML table inside a card."""
    th = t()
    html = '<table class="styled-table">'
    # Header
    html += "<thead><tr>"
    for col in df.columns:
        html += f"<th>{col}</th>"
    html += "</tr></thead>"
    # Body
    html += "<tbody>"
    for _, row in df.iterrows():
        html += "<tr>"
        for val in row:
            # Bold rows that start with ** in markdown
            cell = str(val)
            if cell.startswith("**") and cell.endswith("**"):
                cell = f"<strong>{cell[2:-2]}</strong>"
            html += f"<td>{cell}</td>"
        html += "</tr>"
    html += "</tbody></table>"

    if card_wrap:
        return f'<div class="card">{html}</div>'
    return html


# ---------------------------------------------------------------------------
# Helper: chart layout for current theme
# ---------------------------------------------------------------------------
def themed_layout(**kwargs):
    """Return a dict of Plotly layout properties matching the current theme."""
    th = t()
    base = dict(
        template="none",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, -apple-system, sans-serif", color=th["chart_text"], size=13),
        title_font=dict(color=th["text"], size=16),
        xaxis=dict(
            gridcolor=th["chart_grid"], zerolinecolor=th["chart_grid"],
            tickfont=dict(color=th["chart_text"], size=12),
            title_font=dict(color=th["chart_text"], size=14),
        ),
        yaxis=dict(
            gridcolor=th["chart_grid"], zerolinecolor=th["chart_grid"],
            tickfont=dict(color=th["chart_text"], size=12),
            title_font=dict(color=th["chart_text"], size=14),
        ),
        legend=dict(font=dict(color=th["chart_text"])),
        margin=dict(t=50, b=40, l=60, r=20),
    )
    base.update(kwargs)
    return base


# ---------------------------------------------------------------------------
# Helper functions (business logic unchanged)
# ---------------------------------------------------------------------------
def fmt_millions(val):
    if abs(val) >= 1e9:
        return f"${val / 1e9:,.1f}B"
    return f"${val / 1e6:,.1f}M"


def fmt_currency(val):
    if abs(val) >= 1e9:
        return f"${val / 1e9:,.2f}B"
    if abs(val) >= 1e6:
        return f"${val / 1e6:,.1f}M"
    if abs(val) >= 1e3:
        return f"${val / 1e3:,.0f}K"
    return f"${val:,.0f}"


def fmt_pct(val):
    return f"{val:.1f}%"


def build_sample_data():
    years = [2023, 2024, 2025]

    pnl = pd.DataFrame({
        "Year": years,
        "Revenue": [12_500_000, 17_200_000, 22_100_000],
        "Cost of Goods Sold": [3_750_000, 4_816_000, 5_967_000],
        "Gross Profit": [8_750_000, 12_384_000, 16_133_000],
        "SG&A": [4_500_000, 5_676_000, 6_851_000],
        "R&D": [1_875_000, 2_408_000, 2_873_000],
        "Depreciation & Amortization": [625_000, 860_000, 1_105_000],
        "EBIT": [1_750_000, 3_440_000, 5_304_000],
        "Interest Expense": [200_000, 250_000, 280_000],
        "Pre-Tax Income": [1_550_000, 3_190_000, 5_024_000],
        "Income Tax": [387_500, 797_500, 1_256_000],
        "Net Income": [1_162_500, 2_392_500, 3_768_000],
    })

    bs = pd.DataFrame({
        "Year": years,
        "Cash & Equivalents": [3_200_000, 4_800_000, 7_500_000],
        "Accounts Receivable": [2_083_000, 2_867_000, 3_683_000],
        "Inventory": [0, 0, 0],
        "Other Current Assets": [400_000, 500_000, 600_000],
        "Total Current Assets": [5_683_000, 8_167_000, 11_783_000],
        "PP&E (Net)": [2_500_000, 3_100_000, 3_800_000],
        "Intangible Assets": [1_200_000, 1_500_000, 1_800_000],
        "Other Non-Current Assets": [300_000, 400_000, 500_000],
        "Total Assets": [9_683_000, 13_167_000, 17_883_000],
        "Accounts Payable": [1_000_000, 1_376_000, 1_768_000],
        "Accrued Liabilities": [800_000, 1_032_000, 1_326_000],
        "Short-Term Debt": [500_000, 500_000, 500_000],
        "Total Current Liabilities": [2_300_000, 2_908_000, 3_594_000],
        "Long-Term Debt": [3_000_000, 3_500_000, 3_200_000],
        "Other Non-Current Liabilities": [200_000, 250_000, 300_000],
        "Total Liabilities": [5_500_000, 6_658_000, 7_094_000],
        "Total Equity": [4_183_000, 6_509_000, 10_789_000],
    })

    capex = [800_000, 1_100_000, 1_400_000]
    return pnl, bs, capex, years


FIELD_MAP_PNL = {
    "revenue": ["revenue", "total revenue", "net revenue", "sales", "total sales", "net sales"],
    "cogs": ["cost of goods sold", "cogs", "cost of revenue", "cost of sales"],
    "gross_profit": ["gross profit", "gross margin"],
    "sga": ["sg&a", "sga", "selling general and administrative", "selling general & administrative", "operating expenses"],
    "rd": ["r&d", "research and development", "research & development"],
    "da": ["depreciation & amortization", "depreciation and amortization", "d&a", "depreciation", "amortization"],
    "ebit": ["ebit", "operating income", "operating profit", "income from operations"],
    "interest": ["interest expense", "interest", "finance costs", "finance expense"],
    "pretax": ["pre-tax income", "pretax income", "income before tax", "ebt", "earnings before tax"],
    "tax": ["income tax", "tax expense", "provision for income taxes", "income tax expense"],
    "net_income": ["net income", "net profit", "net earnings", "profit for the period"],
}

FIELD_MAP_BS = {
    "cash": ["cash & equivalents", "cash and equivalents", "cash", "cash and cash equivalents"],
    "ar": ["accounts receivable", "trade receivables", "receivables"],
    "inventory": ["inventory", "inventories"],
    "total_current_assets": ["total current assets", "current assets"],
    "ppe": ["pp&e (net)", "ppe", "property plant and equipment", "property, plant & equipment", "fixed assets", "pp&e"],
    "total_assets": ["total assets"],
    "ap": ["accounts payable", "trade payables", "payables"],
    "accrued": ["accrued liabilities", "accrued expenses", "other current liabilities"],
    "st_debt": ["short-term debt", "current portion of long-term debt", "short term debt", "current debt"],
    "total_current_liabilities": ["total current liabilities", "current liabilities"],
    "lt_debt": ["long-term debt", "long term debt", "non-current debt", "total long-term debt"],
    "total_liabilities": ["total liabilities"],
    "total_equity": ["total equity", "shareholders equity", "stockholders equity", "total shareholders equity"],
}


def auto_detect_field(columns, aliases):
    cols_lower = {c.strip().lower(): c for c in columns}
    for alias in aliases:
        if alias in cols_lower:
            return cols_lower[alias]
    return None


def extract_historical(pnl_df, bs_df, capex_values, years):
    hist = {"years": years}

    for key, aliases in FIELD_MAP_PNL.items():
        col = auto_detect_field(pnl_df.columns, aliases)
        if col:
            hist[key] = pnl_df[col].values.astype(float)

    if "ebit" in hist and "da" in hist:
        hist["ebitda"] = hist["ebit"] + hist["da"]
    elif "ebit" in hist:
        hist["ebitda"] = hist["ebit"]

    for key, aliases in FIELD_MAP_BS.items():
        col = auto_detect_field(bs_df.columns, aliases)
        if col:
            hist[key] = bs_df[col].values.astype(float)

    hist["capex"] = np.array(capex_values, dtype=float)

    ca = hist.get("total_current_assets", np.zeros(len(years)))
    cl = hist.get("total_current_liabilities", np.zeros(len(years)))
    cash = hist.get("cash", np.zeros(len(years)))
    st_debt = hist.get("st_debt", np.zeros(len(years)))
    hist["nwc"] = (ca - cash) - (cl - st_debt)

    total_debt = hist.get("lt_debt", np.zeros(len(years))) + hist.get("st_debt", np.zeros(len(years)))
    hist["net_debt"] = total_debt - cash
    hist["total_debt"] = total_debt

    return hist


def project_dcf(hist, assumptions):
    a = assumptions
    n_proj = 5
    last_rev = hist["revenue"][-1]
    last_year = hist["years"][-1]
    proj_years = [last_year + i + 1 for i in range(n_proj)]

    rev = np.zeros(n_proj)
    for i in range(n_proj):
        growth = a["rev_growth"][i] / 100
        rev[i] = (rev[i - 1] if i > 0 else last_rev) * (1 + growth)

    ebitda_margin = np.array([a["ebitda_margin"][i] / 100 for i in range(n_proj)])
    ebitda = rev * ebitda_margin

    da_pct = np.array([a["da_pct"][i] / 100 for i in range(n_proj)])
    da = rev * da_pct
    ebit = ebitda - da

    tax_rate = a["tax_rate"] / 100
    nopat = ebit * (1 - tax_rate)

    capex_pct = np.array([a["capex_pct"][i] / 100 for i in range(n_proj)])
    capex = rev * capex_pct

    nwc_pct = np.array([a["nwc_pct"][i] / 100 for i in range(n_proj)])
    nwc = rev * nwc_pct
    last_nwc = hist["nwc"][-1]
    delta_nwc = np.zeros(n_proj)
    delta_nwc[0] = nwc[0] - last_nwc
    for i in range(1, n_proj):
        delta_nwc[i] = nwc[i] - nwc[i - 1]

    ufcf = nopat + da - capex - delta_nwc

    rf = a["risk_free"] / 100
    erp = a["equity_risk_premium"] / 100
    size_p = a["size_premium"] / 100
    country_p = a["country_premium"] / 100
    company_p = a["company_premium"] / 100
    beta = a["beta"]
    ke = rf + beta * erp + size_p + country_p + company_p

    kd = a["cost_of_debt"] / 100
    de_ratio = a["de_ratio"] / 100
    wd = de_ratio / (1 + de_ratio)
    we = 1 - wd

    wacc = we * ke + wd * kd * (1 - tax_rate)

    tgr = a["terminal_growth"] / 100
    exit_multiple = a["exit_multiple"]
    ggm_weight = a["ggm_weight"] / 100

    terminal_fcf = ufcf[-1] * (1 + tgr)
    tv_ggm = terminal_fcf / (wacc - tgr) if wacc > tgr else terminal_fcf / 0.001
    tv_exit = ebitda[-1] * exit_multiple

    tv = ggm_weight * tv_ggm + (1 - ggm_weight) * tv_exit

    disc = np.array([(1 + wacc) ** (-(i + 1)) for i in range(n_proj)])
    pv_fcfs = ufcf * disc
    pv_tv = tv * disc[-1]

    enterprise_value = pv_fcfs.sum() + pv_tv

    net_debt = hist["net_debt"][-1]
    equity_value = enterprise_value - net_debt

    shares = a["shares_outstanding"]
    implied_price = equity_value / shares if shares > 0 else 0

    proj = {
        "years": proj_years,
        "revenue": rev,
        "ebitda": ebitda,
        "ebitda_margin": ebitda_margin * 100,
        "da": da,
        "ebit": ebit,
        "nopat": nopat,
        "capex": capex,
        "delta_nwc": delta_nwc,
        "ufcf": ufcf,
        "disc_factor": disc,
        "pv_fcf": pv_fcfs,
    }
    valuation = {
        "wacc": wacc * 100,
        "ke": ke * 100,
        "kd_at": kd * (1 - tax_rate) * 100,
        "we": we * 100,
        "wd": wd * 100,
        "tv_ggm": tv_ggm,
        "tv_exit": tv_exit,
        "tv_blended": tv,
        "pv_fcf_total": pv_fcfs.sum(),
        "pv_tv": pv_tv,
        "enterprise_value": enterprise_value,
        "net_debt": net_debt,
        "equity_value": equity_value,
        "implied_price": implied_price,
        "shares": shares,
    }
    return proj, valuation


def sensitivity_table(hist, assumptions, wacc_range, tgr_range):
    results = np.zeros((len(wacc_range), len(tgr_range)))
    for i, w in enumerate(wacc_range):
        for j, tg in enumerate(tgr_range):
            a = assumptions.copy()
            a_mod = dict(a)
            _, val = project_dcf(hist, a_mod)
            wacc_dec = w / 100
            tgr_dec = tg / 100
            proj_ufcf = project_dcf(hist, a_mod)[0]["ufcf"]
            proj_ebitda = project_dcf(hist, a_mod)[0]["ebitda"]
            ggm_w = a["ggm_weight"] / 100
            exit_m = a["exit_multiple"]

            terminal_fcf = proj_ufcf[-1] * (1 + tgr_dec)
            tv_ggm = terminal_fcf / (wacc_dec - tgr_dec) if wacc_dec > tgr_dec else terminal_fcf / 0.001
            tv_exit = proj_ebitda[-1] * exit_m
            tv = ggm_w * tv_ggm + (1 - ggm_w) * tv_exit

            disc = np.array([(1 + wacc_dec) ** (-(k + 1)) for k in range(5)])
            pv_fcf = (proj_ufcf * disc).sum()
            pv_tv = tv * disc[-1]
            ev = pv_fcf + pv_tv
            eq = ev - hist["net_debt"][-1]
            results[i, j] = eq / a["shares_outstanding"] if a["shares_outstanding"] > 0 else eq / 1e6
    return results


def create_football_field(hist, assumptions):
    base_proj, base_val = project_dcf(hist, assumptions)
    base_ev = base_val["enterprise_value"]
    net_debt = base_val["net_debt"]
    shares = assumptions["shares_outstanding"]

    scenarios = []

    eq_base = (base_ev - net_debt) / shares
    scenarios.append(("DCF - Base Case", eq_base * 0.95, eq_base, eq_base * 1.05))

    for label, delta in [("DCF - WACC Sensitivity", 0)]:
        low_a = dict(assumptions)
        low_a["company_premium"] = assumptions["company_premium"] + 1.0
        _, low_val = project_dcf(hist, low_a)
        low_eq = (low_val["enterprise_value"] - net_debt) / shares

        high_a = dict(assumptions)
        high_a["company_premium"] = max(0, assumptions["company_premium"] - 1.0)
        _, high_val = project_dcf(hist, high_a)
        high_eq = (high_val["enterprise_value"] - net_debt) / shares

        scenarios.append((label, min(low_eq, high_eq), eq_base, max(low_eq, high_eq)))

    ggm_a = dict(assumptions)
    ggm_a["ggm_weight"] = 100
    _, ggm_val = project_dcf(hist, ggm_a)
    ggm_eq = (ggm_val["enterprise_value"] - net_debt) / shares
    low_tgr = dict(ggm_a)
    low_tgr["terminal_growth"] = assumptions["terminal_growth"] - 0.5
    _, low_tgr_val = project_dcf(hist, low_tgr)
    high_tgr = dict(ggm_a)
    high_tgr["terminal_growth"] = assumptions["terminal_growth"] + 0.5
    _, high_tgr_val = project_dcf(hist, high_tgr)
    scenarios.append((
        "Gordon Growth Model",
        (low_tgr_val["enterprise_value"] - net_debt) / shares,
        ggm_eq,
        (high_tgr_val["enterprise_value"] - net_debt) / shares,
    ))

    exit_a = dict(assumptions)
    exit_a["ggm_weight"] = 0
    _, exit_val = project_dcf(hist, exit_a)
    exit_eq = (exit_val["enterprise_value"] - net_debt) / shares
    low_exit = dict(exit_a)
    low_exit["exit_multiple"] = assumptions["exit_multiple"] - 2.0
    _, low_exit_val = project_dcf(hist, low_exit)
    high_exit = dict(exit_a)
    high_exit["exit_multiple"] = assumptions["exit_multiple"] + 2.0
    _, high_exit_val = project_dcf(hist, high_exit)
    scenarios.append((
        "Exit Multiple",
        (low_exit_val["enterprise_value"] - net_debt) / shares,
        exit_eq,
        (high_exit_val["enterprise_value"] - net_debt) / shares,
    ))

    last_rev = hist["revenue"][-1]
    rev_multiples = [3.0, 5.0, 7.0]
    rev_eq = [(last_rev * m - net_debt) / shares for m in rev_multiples]
    scenarios.append(("EV/Revenue (3x-7x)", rev_eq[0], rev_eq[1], rev_eq[2]))

    return scenarios


def build_excel_export(hist, proj, valuation, assumptions, sensitivity):
    NAVY_XL = "#1A2332"
    WHITE_XL = "#FFFFFF"
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        workbook = writer.book

        header_fmt = workbook.add_format({
            "bold": True, "bg_color": NAVY_XL, "font_color": WHITE_XL,
            "border": 1, "font_size": 11,
        })
        money_fmt = workbook.add_format({"num_format": "#,##0", "border": 1})
        pct_fmt = workbook.add_format({"num_format": "0.0%", "border": 1})
        bold_fmt = workbook.add_format({"bold": True, "border": 1})

        # --- Tab 1: Historical ---
        ws1 = workbook.add_worksheet("Historical")
        writer.sheets["Historical"] = ws1
        ws1.set_column("A:A", 30)
        ws1.set_column("B:Z", 15)

        row = 0
        ws1.write(row, 0, "TechFlow Solutions — Historical Financials", workbook.add_format({"bold": True, "font_size": 14, "font_color": NAVY_XL}))
        row += 2
        headers = ["Income Statement"] + [str(y) for y in hist["years"]]
        for c, h in enumerate(headers):
            ws1.write(row, c, h, header_fmt)
        row += 1
        pnl_items = [
            ("Revenue", "revenue"), ("EBITDA", "ebitda"), ("D&A", "da"),
            ("EBIT", "ebit"), ("Net Income", "net_income"),
        ]
        for label, key in pnl_items:
            ws1.write(row, 0, label, bold_fmt)
            for c, val in enumerate(hist.get(key, [])):
                ws1.write(row, c + 1, val, money_fmt)
            row += 1

        row += 1
        headers_bs = ["Balance Sheet"] + [str(y) for y in hist["years"]]
        for c, h in enumerate(headers_bs):
            ws1.write(row, c, h, header_fmt)
        row += 1
        bs_items = [
            ("Cash", "cash"), ("Accounts Receivable", "ar"),
            ("Total Current Assets", "total_current_assets"),
            ("PP&E", "ppe"), ("Total Assets", "total_assets"),
            ("Accounts Payable", "ap"), ("Total Current Liabilities", "total_current_liabilities"),
            ("Long-Term Debt", "lt_debt"), ("Total Equity", "total_equity"),
        ]
        for label, key in bs_items:
            ws1.write(row, 0, label, bold_fmt)
            for c, val in enumerate(hist.get(key, [])):
                ws1.write(row, c + 1, val, money_fmt)
            row += 1

        # --- Tab 2: Projections ---
        ws2 = workbook.add_worksheet("Projections")
        writer.sheets["Projections"] = ws2
        ws2.set_column("A:A", 30)
        ws2.set_column("B:Z", 15)

        row = 0
        ws2.write(row, 0, "5-Year DCF Projection", workbook.add_format({"bold": True, "font_size": 14, "font_color": NAVY_XL}))
        row += 2
        proj_headers = ["Line Item"] + [str(y) for y in proj["years"]]
        for c, h in enumerate(proj_headers):
            ws2.write(row, c, h, header_fmt)
        row += 1
        proj_items = [
            ("Revenue", "revenue"), ("EBITDA", "ebitda"),
            ("EBITDA Margin", "ebitda_margin"), ("D&A", "da"), ("EBIT", "ebit"),
            ("NOPAT", "nopat"), ("CapEx", "capex"),
            ("Change in NWC", "delta_nwc"), ("Unlevered FCF", "ufcf"),
            ("Discount Factor", "disc_factor"), ("PV of FCF", "pv_fcf"),
        ]
        for label, key in proj_items:
            ws2.write(row, 0, label, bold_fmt)
            is_pct = key == "ebitda_margin"
            is_disc = key == "disc_factor"
            for c, val in enumerate(proj[key]):
                if is_pct:
                    ws2.write(row, c + 1, val / 100, pct_fmt)
                elif is_disc:
                    ws2.write(row, c + 1, val, workbook.add_format({"num_format": "0.000x", "border": 1}))
                else:
                    ws2.write(row, c + 1, val, money_fmt)
            row += 1

        # --- Tab 3: Valuation ---
        ws3 = workbook.add_worksheet("Valuation")
        writer.sheets["Valuation"] = ws3
        ws3.set_column("A:A", 35)
        ws3.set_column("B:B", 20)

        row = 0
        ws3.write(row, 0, "Valuation Summary", workbook.add_format({"bold": True, "font_size": 14, "font_color": NAVY_XL}))
        row += 2
        val_items = [
            ("WACC", f"{valuation['wacc']:.1f}%"),
            ("Cost of Equity (Ke)", f"{valuation['ke']:.1f}%"),
            ("After-Tax Cost of Debt", f"{valuation['kd_at']:.1f}%"),
            ("Equity Weight", f"{valuation['we']:.1f}%"),
            ("Debt Weight", f"{valuation['wd']:.1f}%"),
            ("", ""),
            ("Terminal Value — Gordon Growth", fmt_currency(valuation["tv_ggm"])),
            ("Terminal Value — Exit Multiple", fmt_currency(valuation["tv_exit"])),
            ("Terminal Value — Blended", fmt_currency(valuation["tv_blended"])),
            ("", ""),
            ("PV of FCFs", fmt_currency(valuation["pv_fcf_total"])),
            ("PV of Terminal Value", fmt_currency(valuation["pv_tv"])),
            ("Enterprise Value", fmt_currency(valuation["enterprise_value"])),
            ("Less: Net Debt", fmt_currency(valuation["net_debt"])),
            ("Equity Value", fmt_currency(valuation["equity_value"])),
            ("Shares Outstanding", f"{valuation['shares']:,.0f}"),
            ("Implied Price per Share", f"${valuation['implied_price']:,.2f}"),
        ]
        for label, value in val_items:
            ws3.write(row, 0, label, bold_fmt)
            ws3.write(row, 1, value)
            row += 1

        # --- Tab 4: Sensitivity ---
        ws4 = workbook.add_worksheet("Sensitivity")
        writer.sheets["Sensitivity"] = ws4
        ws4.set_column("A:A", 15)
        ws4.set_column("B:Z", 12)

        row = 0
        ws4.write(row, 0, "Sensitivity: Implied Price per Share", workbook.add_format({"bold": True, "font_size": 14, "font_color": NAVY_XL}))
        row += 2
        wacc_vals = [valuation["wacc"] - 2, valuation["wacc"] - 1, valuation["wacc"],
                     valuation["wacc"] + 1, valuation["wacc"] + 2]
        tgr_vals = [assumptions["terminal_growth"] - 1.0, assumptions["terminal_growth"] - 0.5,
                    assumptions["terminal_growth"], assumptions["terminal_growth"] + 0.5,
                    assumptions["terminal_growth"] + 1.0]

        ws4.write(row, 0, "WACC \\ TGR", header_fmt)
        for j, tg in enumerate(tgr_vals):
            ws4.write(row, j + 1, f"{tg:.1f}%", header_fmt)
        row += 1

        for i, w in enumerate(wacc_vals):
            ws4.write(row, 0, f"{w:.1f}%", bold_fmt)
            for j in range(len(tgr_vals)):
                ws4.write(row, j + 1, sensitivity[i, j], workbook.add_format({"num_format": "$#,##0.00", "border": 1}))
            row += 1

        # --- Tab 5: Assumptions ---
        ws5 = workbook.add_worksheet("Assumptions")
        writer.sheets["Assumptions"] = ws5
        ws5.set_column("A:A", 30)
        ws5.set_column("B:F", 15)

        row = 0
        ws5.write(row, 0, "Model Assumptions", workbook.add_format({"bold": True, "font_size": 14, "font_color": NAVY_XL}))
        row += 2

        for label, key, is_list in [
            ("Revenue Growth (%)", "rev_growth", True),
            ("EBITDA Margin (%)", "ebitda_margin", True),
            ("D&A (% of Rev)", "da_pct", True),
            ("CapEx (% of Rev)", "capex_pct", True),
            ("NWC (% of Rev)", "nwc_pct", True),
        ]:
            ws5.write(row, 0, label, bold_fmt)
            if is_list:
                for c, val in enumerate(assumptions[key]):
                    ws5.write(row, c + 1, val / 100, pct_fmt)
            row += 1
        row += 1
        for label, key in [
            ("Tax Rate", "tax_rate"), ("Risk-Free Rate", "risk_free"),
            ("Equity Risk Premium", "equity_risk_premium"), ("Beta", "beta"),
            ("Size Premium", "size_premium"), ("Country Risk Premium", "country_premium"),
            ("Company-Specific Risk", "company_premium"), ("Cost of Debt", "cost_of_debt"),
            ("D/E Ratio", "de_ratio"), ("Terminal Growth", "terminal_growth"),
            ("Exit Multiple", "exit_multiple"), ("GGM Weight (%)", "ggm_weight"),
        ]:
            ws5.write(row, 0, label, bold_fmt)
            ws5.write(row, 1, assumptions[key])
            row += 1

    output.seek(0)
    return output


# ---------------------------------------------------------------------------
# Main App
# ---------------------------------------------------------------------------
def main():
    th = t()

    # -----------------------------------------------------------------------
    # Sidebar — Theme Toggle (at the very top)
    # -----------------------------------------------------------------------
    with st.sidebar:
        st.markdown(f"""
        <div class="theme-toggle">
            <span>Theme</span>
        </div>
        """, unsafe_allow_html=True)
        theme_choice = st.radio(
            "Theme",
            ["Dark", "Light"],
            index=0 if st.session_state.theme == "dark" else 1,
            horizontal=True,
            label_visibility="collapsed",
            key="theme_radio",
        )
        new_theme = "dark" if theme_choice == "Dark" else "light"
        if new_theme != st.session_state.theme:
            st.session_state.theme = new_theme
            st.rerun()

        st.markdown("---")

    # Header
    st.markdown(f"""
    <div class="main-header">
        <h1>DCF Valuation Engine</h1>
        <p>Professional Discounted Cash Flow Analysis &mdash; Built by Juan Mendez</p>
    </div>
    """, unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Sidebar — Data Source (collapsible)
    # -----------------------------------------------------------------------
    with st.sidebar:
        with st.expander("Data Source", expanded=True):
            data_source = st.radio(
                "Choose input method:",
                ["Sample Company (TechFlow Solutions)", "Upload Financial Statements"],
                label_visibility="collapsed",
            )

    pnl_df = bs_df = None
    capex_values = None
    years = None

    if data_source == "Upload Financial Statements":
        with st.sidebar:
            with st.expander("File Upload", expanded=True):
                st.markdown("**Upload P&L (Income Statement)**")
                pnl_file = st.file_uploader("P&L file", type=["xlsx", "csv"], key="pnl", label_visibility="collapsed")
                st.markdown("**Upload Balance Sheet**")
                bs_file = st.file_uploader("Balance Sheet file", type=["xlsx", "csv"], key="bs", label_visibility="collapsed")

        if pnl_file and bs_file:
            if pnl_file.name.endswith(".csv"):
                pnl_df = pd.read_csv(pnl_file)
            else:
                pnl_df = pd.read_excel(pnl_file)
            if bs_file.name.endswith(".csv"):
                bs_df = pd.read_csv(bs_file)
            else:
                bs_df = pd.read_excel(bs_file)

            year_col_pnl = auto_detect_field(pnl_df.columns, ["year", "fiscal year", "period"])
            if year_col_pnl:
                years = pnl_df[year_col_pnl].tolist()
            else:
                years = list(range(1, len(pnl_df) + 1))

            with st.sidebar:
                with st.expander("CapEx Input", expanded=True):
                    st.markdown("**CapEx values (comma-separated)**")
                    capex_input = st.text_input("CapEx", value=",".join(["0"] * len(years)))
                    try:
                        capex_values = [float(x.strip()) for x in capex_input.split(",")]
                    except ValueError:
                        capex_values = [0.0] * len(years)
        else:
            st.info("Please upload both P&L and Balance Sheet files in the sidebar to proceed, or switch to sample data.")
            return
    else:
        pnl_df, bs_df, capex_values, years = build_sample_data()

    # Extract historicals
    hist = extract_historical(pnl_df, bs_df, capex_values, years)

    if "revenue" not in hist:
        st.error("Could not detect a 'Revenue' column in the uploaded P&L. Please ensure the file contains a column named Revenue, Sales, or similar.")
        return

    # -----------------------------------------------------------------------
    # Sidebar — Assumptions (collapsible sections)
    # -----------------------------------------------------------------------
    last_rev = hist["revenue"][-1]
    last_ebitda_margin = (hist["ebitda"][-1] / hist["revenue"][-1]) * 100 if "ebitda" in hist else 25.0
    last_da_pct = (hist["da"][-1] / hist["revenue"][-1]) * 100 if "da" in hist else 5.0
    last_capex_pct = (hist["capex"][-1] / hist["revenue"][-1]) * 100 if hist["capex"][-1] > 0 else 6.0
    last_nwc_pct = (hist["nwc"][-1] / hist["revenue"][-1]) * 100

    if len(hist["revenue"]) >= 2:
        hist_growth = ((hist["revenue"][-1] / hist["revenue"][-2]) - 1) * 100
    else:
        hist_growth = 20.0

    default_growth = [
        round(hist_growth * 0.85, 1),
        round(hist_growth * 0.70, 1),
        round(hist_growth * 0.55, 1),
        round(hist_growth * 0.45, 1),
        round(hist_growth * 0.35, 1),
    ]

    rev_growth = []
    ebitda_margin = []
    da_pct = []
    capex_pct = []
    nwc_pct = []

    proj_years_labels = [str(years[-1] + i + 1) for i in range(5)]

    with st.sidebar:
        with st.expander("Growth & Margin Assumptions", expanded=False):
            for i in range(5):
                st.markdown(f"**Year {proj_years_labels[i]}**")
                rg = st.slider(f"Revenue Growth (%)", -20.0, 60.0, default_growth[i], 0.5, key=f"rg_{i}", format="%.1f")
                em = st.slider(f"EBITDA Margin (%)", 0.0, 60.0, round(min(last_ebitda_margin + i * 0.5, 45.0), 1), 0.5, key=f"em_{i}", format="%.1f")
                dp = st.slider(f"D&A (% of Rev)", 0.0, 20.0, round(last_da_pct, 1), 0.5, key=f"da_{i}", format="%.1f")
                cp = st.slider(f"CapEx (% of Rev)", 0.0, 25.0, round(last_capex_pct, 1), 0.5, key=f"capex_{i}", format="%.1f")
                nw = st.slider(f"NWC (% of Rev)", -10.0, 30.0, round(last_nwc_pct, 1), 0.5, key=f"nwc_{i}", format="%.1f")
                rev_growth.append(rg)
                ebitda_margin.append(em)
                da_pct.append(dp)
                capex_pct.append(cp)
                nwc_pct.append(nw)
                if i < 4:
                    st.markdown("---")

        with st.expander("WACC Assumptions", expanded=False):
            risk_free = st.slider("Risk-Free Rate (%)", 0.0, 8.0, 4.2, 0.1, format="%.1f")
            equity_risk_premium = st.slider("Equity Risk Premium (%)", 0.0, 12.0, 5.5, 0.1, format="%.1f")
            beta = st.slider("Beta", 0.0, 3.0, 1.15, 0.05, format="%.1f")
            size_premium = st.slider("Size Premium (%)", 0.0, 8.0, 2.5, 0.1, format="%.1f")
            country_premium = st.slider("Country Risk Premium (%)", 0.0, 10.0, 0.0, 0.1, format="%.1f")
            company_premium = st.slider("Company-Specific Risk (%)", 0.0, 10.0, 1.5, 0.1, format="%.1f")
            st.markdown("---")
            st.markdown("**Capital Structure**")
            cost_of_debt = st.slider("Pre-Tax Cost of Debt (%)", 0.0, 15.0, 5.5, 0.1, format="%.1f")
            de_ratio = st.slider("Debt-to-Equity Ratio (%)", 0.0, 200.0, 30.0, 5.0, format="%.1f")
            tax_rate = st.slider("Tax Rate (%)", 0.0, 50.0, 25.0, 0.5, format="%.1f")

        with st.expander("Terminal Value", expanded=False):
            terminal_growth = st.slider("Terminal Growth Rate (%)", 0.0, 5.0, 2.5, 0.1, format="%.1f")
            exit_multiple = st.slider("Exit EV/EBITDA Multiple", 3.0, 30.0, 12.0, 0.5, format="%.1f")
            ggm_weight = st.slider("GGM Weight (% vs. Exit Multiple)", 0, 100, 50, 5)

        with st.expander("Share Data", expanded=False):
            shares_outstanding = st.number_input("Shares Outstanding", min_value=1, value=10_000_000, step=100_000)

    # Assemble assumptions dict
    assumptions = {
        "rev_growth": rev_growth,
        "ebitda_margin": ebitda_margin,
        "da_pct": da_pct,
        "capex_pct": capex_pct,
        "nwc_pct": nwc_pct,
        "tax_rate": tax_rate,
        "risk_free": risk_free,
        "equity_risk_premium": equity_risk_premium,
        "beta": beta,
        "size_premium": size_premium,
        "country_premium": country_premium,
        "company_premium": company_premium,
        "cost_of_debt": cost_of_debt,
        "de_ratio": de_ratio,
        "terminal_growth": terminal_growth,
        "exit_multiple": exit_multiple,
        "ggm_weight": ggm_weight,
        "shares_outstanding": shares_outstanding,
    }

    # -----------------------------------------------------------------------
    # Run DCF
    # -----------------------------------------------------------------------
    proj, valuation = project_dcf(hist, assumptions)

    # -----------------------------------------------------------------------
    # KPI Cards
    # -----------------------------------------------------------------------
    c1, c2, c3, c4, c5 = st.columns(5)
    kpis = [
        ("Enterprise Value", fmt_currency(valuation["enterprise_value"])),
        ("Equity Value", fmt_currency(valuation["equity_value"])),
        ("Implied Price / Share", f"${valuation['implied_price']:,.2f}"),
        ("WACC", f"{valuation['wacc']:.1f}%"),
        ("Terminal Value (Blended)", fmt_currency(valuation["tv_blended"])),
    ]
    for col, (label, value) in zip([c1, c2, c3, c4, c5], kpis):
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="spacer"></div>', unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Tab layout
    # -----------------------------------------------------------------------
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "Historical Data", "Projected Financials", "FCF & Valuation",
        "Sensitivity Analysis", "Football Field", "Export",
    ])

    # --- Tab 1: Historical Data ---
    with tab1:
        st.markdown('<div class="section-header">Historical Income Statement</div>', unsafe_allow_html=True)

        hist_pnl_display = pd.DataFrame({
            "Metric": ["Revenue", "COGS", "Gross Profit", "EBITDA", "D&A", "EBIT", "Net Income"],
        })
        hist_keys = ["revenue", "cogs", "gross_profit", "ebitda", "da", "ebit", "net_income"]
        for i, y in enumerate(hist["years"]):
            hist_pnl_display[str(y)] = [
                f"${hist.get(k, np.zeros(len(hist['years'])))[i]:,.0f}" if k in hist else "N/A"
                for k in hist_keys
            ]
        st.markdown(render_table(hist_pnl_display), unsafe_allow_html=True)

        st.markdown('<div class="spacer"></div>', unsafe_allow_html=True)

        # Margin analysis chart
        if "revenue" in hist and "ebitda" in hist:
            margins_df = pd.DataFrame({
                "Year": [str(y) for y in hist["years"]],
                "Gross Margin": (hist.get("gross_profit", hist["revenue"]) / hist["revenue"]) * 100,
                "EBITDA Margin": (hist["ebitda"] / hist["revenue"]) * 100,
                "Net Margin": (hist.get("net_income", np.zeros(len(hist["years"]))) / hist["revenue"]) * 100,
            })
            fig_margins = go.Figure()
            for col_name, color in [("Gross Margin", th["chart_bar_secondary"]), ("EBITDA Margin", th["chart_bar_primary"]), ("Net Margin", th["chart_bar_muted"])]:
                fig_margins.add_trace(go.Bar(
                    x=margins_df["Year"], y=margins_df[col_name],
                    name=col_name, marker_color=color,
                    text=[f"{v:.1f}%" for v in margins_df[col_name]],
                    textposition="outside",
                    textfont=dict(color=th["chart_text"]),
                ))
            fig_margins.update_layout(
                **themed_layout(
                    title="Historical Margin Analysis",
                    barmode="group",
                    yaxis_title="Margin (%)",
                    height=400,
                    legend=dict(font=dict(color=th["chart_text"])),
                )
            )
            st.plotly_chart(fig_margins, use_container_width=True)
    
        st.markdown('<div class="section-header">Historical Balance Sheet (Selected Items)</div>', unsafe_allow_html=True)
        bs_display = pd.DataFrame({"Metric": ["Cash", "Accounts Receivable", "Total Current Assets", "PP&E", "Total Assets",
                                               "Accounts Payable", "Total Current Liabilities", "Long-Term Debt", "Total Equity"]})
        bs_keys = ["cash", "ar", "total_current_assets", "ppe", "total_assets", "ap", "total_current_liabilities", "lt_debt", "total_equity"]
        for i, y in enumerate(hist["years"]):
            bs_display[str(y)] = [
                f"${hist.get(k, np.zeros(len(hist['years'])))[i]:,.0f}" if k in hist else "N/A"
                for k in bs_keys
            ]
        st.markdown(render_table(bs_display), unsafe_allow_html=True)

    # --- Tab 2: Projected Financials ---
    with tab2:
        st.markdown('<div class="section-header">5-Year Projected Income Statement</div>', unsafe_allow_html=True)

        proj_display = pd.DataFrame({"Metric": [
            "Revenue", "Revenue Growth", "EBITDA", "EBITDA Margin",
            "D&A", "EBIT", "NOPAT",
        ]})
        for i, y in enumerate(proj["years"]):
            proj_display[str(y)] = [
                f"${proj['revenue'][i]:,.0f}",
                f"{assumptions['rev_growth'][i]:.1f}%",
                f"${proj['ebitda'][i]:,.0f}",
                f"{proj['ebitda_margin'][i]:.1f}%",
                f"${proj['da'][i]:,.0f}",
                f"${proj['ebit'][i]:,.0f}",
                f"${proj['nopat'][i]:,.0f}",
            ]
        st.markdown(render_table(proj_display), unsafe_allow_html=True)

        st.markdown('<div class="spacer"></div>', unsafe_allow_html=True)

        # Revenue bridge chart
        all_years = [str(y) for y in hist["years"]] + [str(y) for y in proj["years"]]
        all_rev = list(hist["revenue"]) + list(proj["revenue"])
        colors = [th["chart_bar_muted"]] * len(hist["years"]) + [th["chart_bar_primary"]] * 5

        fig_rev = go.Figure()
        fig_rev.add_trace(go.Bar(
            x=all_years, y=[v / 1e6 for v in all_rev],
            marker_color=colors,
            text=[f"${v / 1e6:,.1f}M" for v in all_rev],
            textposition="outside",
            textfont=dict(color=th["chart_text"]),
        ))
        fig_rev.update_layout(
            **themed_layout(
                title="Revenue Trajectory (Historical + Projected)",
                yaxis_title="Revenue ($M)",
                height=400,
                showlegend=False,
            )
        )
        st.plotly_chart(fig_rev, use_container_width=True)

        # EBITDA margin evolution
        all_ebitda_margin = list((hist.get("ebitda", np.zeros(len(hist["years"]))) / hist["revenue"]) * 100) + list(proj["ebitda_margin"])
        fig_margin_proj = go.Figure()
        fig_margin_proj.add_trace(go.Scatter(
            x=all_years, y=all_ebitda_margin,
            mode="lines+markers+text",
            text=[f"{v:.1f}%" for v in all_ebitda_margin],
            textposition="top center",
            textfont=dict(color=th["chart_text"]),
            line=dict(color=th["accent"], width=3),
            marker=dict(size=10, color=th["accent"]),
        ))
        fig_margin_proj.update_layout(
            **themed_layout(
                title="EBITDA Margin Evolution",
                yaxis_title="EBITDA Margin (%)",
                height=350,
            )
        )
        st.plotly_chart(fig_margin_proj, use_container_width=True)

    # --- Tab 3: FCF & Valuation ---
    with tab3:
        st.markdown('<div class="section-header">Unlevered Free Cash Flow Build-Up</div>', unsafe_allow_html=True)

        fcf_display = pd.DataFrame({"Component": [
            "NOPAT", "(+) D&A", "(-) CapEx", "(-) Change in NWC",
            "= Unlevered FCF", "Discount Factor", "PV of FCF",
        ]})
        for i, y in enumerate(proj["years"]):
            fcf_display[str(y)] = [
                f"${proj['nopat'][i]:,.0f}",
                f"${proj['da'][i]:,.0f}",
                f"(${proj['capex'][i]:,.0f})",
                f"{'(' if proj['delta_nwc'][i] > 0 else ''}${abs(proj['delta_nwc'][i]):,.0f}{')'  if proj['delta_nwc'][i] > 0 else ''}",
                f"${proj['ufcf'][i]:,.0f}",
                f"{proj['disc_factor'][i]:.4f}",
                f"${proj['pv_fcf'][i]:,.0f}",
            ]
        st.markdown(render_table(fcf_display), unsafe_allow_html=True)

        st.markdown('<div class="spacer"></div>', unsafe_allow_html=True)

        # FCF waterfall
        fig_fcf = go.Figure(go.Waterfall(
            x=["NOPAT", "D&A", "CapEx", "NWC Change", "UFCF"],
            y=[proj["nopat"][-1], proj["da"][-1], -proj["capex"][-1], -proj["delta_nwc"][-1], 0],
            measure=["relative", "relative", "relative", "relative", "total"],
            connector={"line": {"color": th["text_muted"]}},
            increasing={"marker": {"color": th["chart_bar_primary"]}},
            decreasing={"marker": {"color": "#E74C3C"}},
            totals={"marker": {"color": th["accent"]}},
            text=[fmt_currency(v) for v in [proj["nopat"][-1], proj["da"][-1], -proj["capex"][-1], -proj["delta_nwc"][-1], proj["ufcf"][-1]]],
            textposition="outside",
            textfont=dict(color=th["chart_text"]),
        ))
        fig_fcf.update_layout(
            **themed_layout(
                title=f"FCF Waterfall — Year {proj['years'][-1]}",
                height=420,
            )
        )
        st.plotly_chart(fig_fcf, use_container_width=True)

        # Valuation summary
        st.markdown('<div class="section-header">Valuation Summary</div>', unsafe_allow_html=True)

        col_left, col_right = st.columns(2)

        with col_left:
            wacc_data = pd.DataFrame({
                "Component": [
                    "Risk-Free Rate", f"Beta x ERP ({beta:.1f} x {equity_risk_premium:.1f}%)",
                    "Size Premium", "Country Risk Premium", "Company-Specific Risk",
                    "Cost of Equity (Ke)", "",
                    "Pre-Tax Cost of Debt", "Tax Shield", "After-Tax Cost of Debt",
                    "", f"Equity Weight ({valuation['we']:.1f}%)",
                    f"Debt Weight ({valuation['wd']:.1f}%)", "**WACC**",
                ],
                "Value": [
                    f"{risk_free:.1f}%", f"{beta * equity_risk_premium:.1f}%",
                    f"{size_premium:.1f}%", f"{country_premium:.1f}%", f"{company_premium:.1f}%",
                    f"**{valuation['ke']:.1f}%**", "",
                    f"{cost_of_debt:.1f}%", f"x (1 - {tax_rate:.0f}%)", f"**{valuation['kd_at']:.1f}%**",
                    "", f"{valuation['we']:.1f}% x {valuation['ke']:.1f}%",
                    f"{valuation['wd']:.1f}% x {valuation['kd_at']:.1f}%", f"**{valuation['wacc']:.1f}%**",
                ],
            })
            st.markdown(f'<div class="section-header" style="font-size:1rem;">WACC Build-Up</div>', unsafe_allow_html=True)
            st.markdown(render_table(wacc_data), unsafe_allow_html=True)

        with col_right:
            bridge_data = pd.DataFrame({
                "Item": [
                    "PV of Projected FCFs",
                    "PV of Terminal Value",
                    "**Enterprise Value**",
                    "Less: Total Debt",
                    "Plus: Cash & Equivalents",
                    "**Equity Value**",
                    "Shares Outstanding",
                    "**Implied Price per Share**",
                ],
                "Value": [
                    fmt_currency(valuation["pv_fcf_total"]),
                    fmt_currency(valuation["pv_tv"]),
                    f"**{fmt_currency(valuation['enterprise_value'])}**",
                    f"({fmt_currency(hist['total_debt'][-1])})",
                    fmt_currency(hist['cash'][-1]),
                    f"**{fmt_currency(valuation['equity_value'])}**",
                    f"{shares_outstanding:,.0f}",
                    f"**${valuation['implied_price']:,.2f}**",
                ],
            })
            st.markdown(f'<div class="section-header" style="font-size:1rem;">EV-to-Equity Bridge</div>', unsafe_allow_html=True)
            st.markdown(render_table(bridge_data), unsafe_allow_html=True)

        # Terminal value breakdown
        st.markdown('<div class="section-header">Terminal Value Composition</div>', unsafe_allow_html=True)
        tv_col1, tv_col2 = st.columns(2)
        with tv_col1:
            tv_labels = ["Gordon Growth Model", "Exit Multiple"]
            tv_values = [valuation["tv_ggm"], valuation["tv_exit"]]
            fig_tv = go.Figure(data=[go.Pie(
                labels=tv_labels, values=tv_values,
                marker=dict(colors=[th["chart_bar_primary"], th["accent"]]),
                textinfo="label+percent",
                textfont=dict(size=13, color=th["chart_text"]),
                hole=0.4,
            )])
            fig_tv.update_layout(
                **themed_layout(
                    title="Terminal Value Methods",
                    height=350,
                    showlegend=False,
                )
            )
            st.plotly_chart(fig_tv, use_container_width=True)
        with tv_col2:
            ev_labels = ["PV of FCFs", "PV of Terminal Value"]
            ev_values = [valuation["pv_fcf_total"], valuation["pv_tv"]]
            fig_ev = go.Figure(data=[go.Pie(
                labels=ev_labels, values=ev_values,
                marker=dict(colors=[th["chart_bar_primary"], th["accent"]]),
                textinfo="label+percent",
                textfont=dict(size=13, color=th["chart_text"]),
                hole=0.4,
            )])
            fig_ev.update_layout(
                **themed_layout(
                    title="Enterprise Value Composition",
                    height=350,
                    showlegend=False,
                )
            )
            st.plotly_chart(fig_ev, use_container_width=True)

    # --- Tab 4: Sensitivity Analysis ---
    with tab4:
        st.markdown('<div class="section-header">Sensitivity Table: Implied Price per Share</div>', unsafe_allow_html=True)
        st.markdown(f'<p style="color:{th["text_secondary"]}; font-size:0.9rem;">WACC (rows) vs. Terminal Growth Rate (columns)</p>', unsafe_allow_html=True)

        wacc_range = [valuation["wacc"] - 2, valuation["wacc"] - 1, valuation["wacc"],
                      valuation["wacc"] + 1, valuation["wacc"] + 2]
        tgr_range = [assumptions["terminal_growth"] - 1.0, assumptions["terminal_growth"] - 0.5,
                     assumptions["terminal_growth"], assumptions["terminal_growth"] + 0.5,
                     assumptions["terminal_growth"] + 1.0]

        sens_matrix = sensitivity_table(hist, assumptions, wacc_range, tgr_range)

        # Build per-cell text font colors for readability
        z_min = sens_matrix.min()
        z_max = sens_matrix.max()
        z_range = z_max - z_min if z_max != z_min else 1.0

        x_labels = [f"{tg:.1f}%" for tg in tgr_range]
        y_labels = [f"{w:.1f}%" for w in wacc_range]

        # Use numeric axes so annotations position correctly
        x_nums = list(tgr_range)
        y_nums = list(wacc_range)

        fig_sens = go.Figure(data=go.Heatmap(
            z=sens_matrix,
            x=x_nums,
            y=y_nums,
            colorscale=[
                [0.0, "#DC2626"],
                [0.25, "#FBBF24"],
                [0.5, "#FEF3C7"],
                [0.75, "#86EFAC"],
                [1.0, "#16A34A"],
            ],
            showscale=True,
            colorbar=dict(
                title=dict(text="Price/Share", font=dict(color=th["chart_text"])),
                tickfont=dict(color=th["chart_text"]),
            ),
            hovertemplate="WACC: %{y:.1f}%<br>TGR: %{x:.1f}%<br>Price: $%{z:.2f}<extra></extra>",
        ))
        # Per-cell price annotations with contrast colors
        for i, row in enumerate(sens_matrix):
            for j, v in enumerate(row):
                norm = (v - z_min) / z_range if z_range else 0.5
                font_color = "#1E293B" if norm > 0.35 else "#FFFFFF"
                fig_sens.add_annotation(
                    x=x_nums[j], y=y_nums[i],
                    text=f"${v:,.2f}",
                    showarrow=False,
                    font=dict(size=14, color=font_color),
                )
        sens_layout = themed_layout(
            title="WACC vs. Terminal Growth Rate — Implied Share Price",
            height=500,
            margin=dict(t=60, b=60, l=80, r=20),
        )
        sens_layout["xaxis"]["title"] = dict(text="Terminal Growth Rate", font=dict(color=th["chart_text"], size=14))
        sens_layout["xaxis"]["ticksuffix"] = "%"
        sens_layout["xaxis"]["tickfont"] = dict(color=th["chart_text"], size=12)
        sens_layout["yaxis"]["title"] = dict(text="WACC", font=dict(color=th["chart_text"], size=14))
        sens_layout["yaxis"]["ticksuffix"] = "%"
        sens_layout["yaxis"]["tickfont"] = dict(color=th["chart_text"], size=12)
        sens_layout["yaxis"]["autorange"] = "reversed"
        sens_layout["yaxis"]["gridcolor"] = th["chart_grid"]
        fig_sens.update_layout(**sens_layout)
        st.plotly_chart(fig_sens, use_container_width=True)

        # Sensitivity table (HTML)
        st.markdown('<div class="spacer"></div>', unsafe_allow_html=True)
        sens_df = pd.DataFrame(
            [[f"${v:,.2f}" for v in row] for row in sens_matrix],
            index=[f"{w:.1f}%" for w in wacc_range],
            columns=[f"{tg:.1f}%" for tg in tgr_range],
        )
        sens_df.insert(0, "WACC \\ TGR", sens_df.index)
        sens_df = sens_df.reset_index(drop=True)
        st.markdown(render_table(sens_df), unsafe_allow_html=True)

    # --- Tab 5: Football Field ---
    with tab5:
        st.markdown('<div class="section-header">Football Field — Valuation Range</div>', unsafe_allow_html=True)

        scenarios = create_football_field(hist, assumptions)
        labels = [s[0] for s in scenarios]
        lows = [s[1] for s in scenarios]
        mids = [s[2] for s in scenarios]
        highs = [s[3] for s in scenarios]

        # Vibrant bar colors for football field
        ff_colors = ["#3B82F6", "#8B5CF6", "#06B6D4", "#F59E0B", "#10B981"]

        fig_ff = go.Figure()

        for i, (label, lo, mid, hi) in enumerate(zip(labels, lows, mids, highs)):
            bar_color = ff_colors[i % len(ff_colors)]
            fig_ff.add_trace(go.Bar(
                y=[label], x=[hi - lo], base=[lo],
                orientation="h",
                marker=dict(color=bar_color, opacity=0.7),
                showlegend=False,
                hoverinfo="skip",
            ))
            fig_ff.add_trace(go.Scatter(
                x=[mid], y=[label],
                mode="markers+text",
                marker=dict(color=th["accent"], size=14, symbol="diamond", line=dict(width=2, color=th["text"])),
                text=[f"${mid:,.2f}"],
                textposition="top center",
                textfont=dict(size=11, color=th["chart_text"]),
                showlegend=False,
            ))
            fig_ff.add_annotation(
                x=lo, y=label, text=f"${lo:,.2f}", showarrow=False,
                xanchor="right", xshift=-8, font=dict(size=10, color=th["text_secondary"]),
            )
            fig_ff.add_annotation(
                x=hi, y=label, text=f"${hi:,.2f}", showarrow=False,
                xanchor="left", xshift=8, font=dict(size=10, color=th["text_secondary"]),
            )

        base_price = valuation["implied_price"]
        fig_ff.add_vline(
            x=base_price, line_dash="dash", line_color=th["accent"], line_width=2,
            annotation_text=f"Base: ${base_price:,.2f}",
            annotation_position="top",
            annotation_font=dict(color=th["accent"], size=12),
        )

        ff_layout = themed_layout(
            title="Implied Share Price — Multiple Methodologies",
            xaxis_title="Implied Price per Share ($)",
            height=500,
            margin=dict(l=200, t=50, b=40, r=20),
        )
        ff_layout["yaxis"]["categoryorder"] = "array"
        ff_layout["yaxis"]["categoryarray"] = list(reversed(labels))
        ff_layout["yaxis"]["gridcolor"] = th["chart_grid"]
        fig_ff.update_layout(**ff_layout)
        st.plotly_chart(fig_ff, use_container_width=True)

        st.markdown(f"""
        <div class="card" style="color:{th['text_secondary']}; font-size:0.88rem; line-height:1.7;">
            <strong style="color:{th['text']};">Methodology Notes:</strong><br>
            <strong>DCF Base Case</strong> — Current assumptions +/- 5%<br>
            <strong>WACC Sensitivity</strong> — Base WACC +/- 1.0%<br>
            <strong>Gordon Growth Model</strong> — 100% GGM terminal value, TGR +/- 0.5%<br>
            <strong>Exit Multiple</strong> — 100% exit multiple terminal value, multiple +/- 2.0x<br>
            <strong>EV/Revenue</strong> — Last twelve months revenue at 3x / 5x / 7x multiples
        </div>
        """, unsafe_allow_html=True)

    # --- Tab 6: Export ---
    with tab6:
        st.markdown('<div class="section-header">Export Model</div>', unsafe_allow_html=True)

        st.markdown(f"""
        <div class="card">
            <p style="color:{th['text']};">Download the complete DCF model as a multi-tab Excel workbook with formatted tables.</p>
        </div>
        """, unsafe_allow_html=True)

        excel_data = build_excel_export(hist, proj, valuation, assumptions, sens_matrix)
        st.download_button(
            label="Download DCF Model (.xlsx)",
            data=excel_data,
            file_name="DCF_Valuation_Model.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        st.markdown(f"""
        <div class="card" style="color:{th['text_secondary']}; font-size:0.88rem; line-height:1.8;">
            <strong style="color:{th['text']};">Workbook contains:</strong><br>
            1. <strong>Historical</strong> — Income statement and balance sheet<br>
            2. <strong>Projections</strong> — 5-year projected financials with FCF build-up<br>
            3. <strong>Valuation</strong> — WACC build-up, terminal value, EV-to-equity bridge<br>
            4. <strong>Sensitivity</strong> — WACC vs. terminal growth rate matrix<br>
            5. <strong>Assumptions</strong> — All model inputs for audit trail
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
