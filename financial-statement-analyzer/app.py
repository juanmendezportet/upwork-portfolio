"""
Financial Statement Analyzer
Streamlit app for automated financial statement analysis, ratio calculation, and health scoring.
"""

import io
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from rapidfuzz import fuzz
import xlsxwriter

# ──────────────────────────────────────────────
# Page config & Theme
# ──────────────────────────────────────────────

st.set_page_config(
    page_title="Financial Statement Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "theme" not in st.session_state:
    st.session_state.theme = "dark"

THEMES = {
    "dark": {
        "bg": "#0F1724", "bg_secondary": "#1A2332", "card_bg": "#1A2332", "card_border": "#2A3A4E",
        "text": "#FFFFFF", "text_secondary": "#B0BEC5", "text_muted": "#8899AA",
        "accent": "#3B82F6", "accent_light": "#1E3A5F",
        "success": "#4ade80", "warning": "#fbbf24", "danger": "#f87171",
        "table_header_bg": "#2A3A4E", "table_row_alt": "#1F2D3D", "table_row": "#1A2332",
        "sidebar_bg": "#0F1724", "sidebar_input_bg": "#1A2332", "sidebar_input_border": "#2A3A4E",
        "chart_text": "#FFFFFF", "chart_grid": "rgba(255,255,255,0.06)",
        "shadow": "0 4px 24px rgba(0,0,0,0.3)",
        "btn_bg": "#E2E8F0", "btn_text": "#0F172A", "btn_hover": "#CBD5E1",
        "flag_red_bg": "#371520", "flag_red_text": "#fca5a5", "flag_red_border": "#f87171",
        "flag_yellow_bg": "#372314", "flag_yellow_text": "#fde68a", "flag_yellow_border": "#fbbf24",
        "flag_green_bg": "#14332a", "flag_green_text": "#86efac", "flag_green_border": "#4ade80",
    },
    "light": {
        "bg": "#F8FAFC", "bg_secondary": "#F1F5F9", "card_bg": "#FFFFFF", "card_border": "#E2E8F0",
        "text": "#0F172A", "text_secondary": "#475569", "text_muted": "#64748B",
        "accent": "#3B82F6", "accent_light": "#EFF6FF",
        "success": "#16a34a", "warning": "#ca8a04", "danger": "#dc2626",
        "table_header_bg": "#EFF6FF", "table_row_alt": "#F8FAFC", "table_row": "#FFFFFF",
        "sidebar_bg": "#FFFFFF", "sidebar_input_bg": "#F1F5F9", "sidebar_input_border": "#CBD5E1",
        "chart_text": "#0F172A", "chart_grid": "rgba(0,0,0,0.08)",
        "shadow": "0 1px 3px rgba(0,0,0,0.06), 0 2px 8px rgba(0,0,0,0.04)",
        "btn_bg": "#1E293B", "btn_text": "#FFFFFF", "btn_hover": "#334155",
        "flag_red_bg": "#fef2f2", "flag_red_text": "#991b1b", "flag_red_border": "#dc2626",
        "flag_yellow_bg": "#fffbeb", "flag_yellow_text": "#854d0e", "flag_yellow_border": "#ca8a04",
        "flag_green_bg": "#f0fdf4", "flag_green_text": "#166534", "flag_green_border": "#16a34a",
    },
}


def t():
    return THEMES[st.session_state.theme]


def inject_css():
    th = t()
    st.markdown(f"""<style>
    :root {{
        --primary-color: {th["accent"]};
        --background-color: {th["bg"]};
        --secondary-background-color: {th["bg_secondary"]};
        --text-color: {th["text"]};
    }}

    .stApp {{ background-color: {th["bg"]}; }}
    .stApp header {{ background-color: {th["bg"]}; }}
    .stApp [data-testid="stHeader"] {{ background-color: {th["bg"]}; }}

    /* Main text */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp li,
    .stApp span, .stApp label, .stApp div {{
        color: {th["text"]};
    }}
    .stMarkdown p {{ color: {th["text"]}; }}
    .stMarkdown a {{ color: {th["accent"]}; }}

    /* Main header */
    .main-header {{
        text-align: center;
        padding: 1.5rem 0 1rem 0;
        margin-bottom: 1rem;
    }}
    .main-header h1 {{
        font-size: 2rem;
        font-weight: 800;
        color: {th["text"]};
        margin: 0;
    }}
    .main-header p {{
        color: {th["text_secondary"]};
        font-size: 0.95rem;
        margin: 0.25rem 0 0 0;
    }}

    /* KPI card */
    .kpi-card {{
        background: {th["card_bg"]};
        border: 1px solid {th["card_border"]};
        border-radius: 10px;
        padding: 20px 16px;
        box-shadow: {th["shadow"]};
        text-align: center;
        border-top: 3px solid {th["accent"]};
    }}
    .kpi-card .label {{ font-size: 0.78rem; color: {th["text_secondary"]}; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px; }}
    .kpi-card .value {{ font-size: 1.55rem; font-weight: 700; color: {th["text"]}; }}
    .kpi-card .delta-pos {{ font-size: 0.82rem; color: {th["success"]}; font-weight: 600; }}
    .kpi-card .delta-neg {{ font-size: 0.82rem; color: {th["danger"]}; font-weight: 600; }}
    .kpi-card .delta-neutral {{ font-size: 0.82rem; color: {th["text_secondary"]}; font-weight: 600; }}

    /* Section headers */
    .section-header {{
        font-size: 1.1rem;
        font-weight: 600;
        color: {th["text"]};
        border-bottom: 2px solid {th["accent"]};
        padding-bottom: 6px;
        margin-top: 24px;
        margin-bottom: 16px;
    }}

    /* Health score gauge label */
    .health-badge {{
        display: inline-block;
        padding: 6px 18px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 1.1rem;
        color: #ffffff;
    }}
    .health-excellent {{ background: {th["success"]}; }}
    .health-good {{ background: #65a30d; }}
    .health-fair {{ background: {th["warning"]}; }}
    .health-weak {{ background: #ea580c; }}
    .health-critical {{ background: {th["danger"]}; }}

    /* Flag cards */
    .flag-card {{
        background: {th["flag_red_bg"]};
        border-left: 4px solid {th["flag_red_border"]};
        border-radius: 6px;
        padding: 12px 16px;
        margin-bottom: 8px;
        font-size: 0.9rem;
        color: {th["flag_red_text"]};
    }}
    .flag-card.warning {{
        background: {th["flag_yellow_bg"]};
        border-left-color: {th["flag_yellow_border"]};
        color: {th["flag_yellow_text"]};
    }}
    .flag-card.ok {{
        background: {th["flag_green_bg"]};
        border-left-color: {th["flag_green_border"]};
        color: {th["flag_green_text"]};
    }}

    /* Sidebar */
    [data-testid="stSidebar"] {{ background-color: {th["sidebar_bg"]}; }}
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] .stMarkdown h3,
    [data-testid="stSidebar"] .stMarkdown h4,
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stMarkdown span,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
        color: {th["text"]} !important;
    }}
    [data-testid="stSidebar"] hr {{ border-color: {th["card_border"]}; }}

    /* Sidebar expanders */
    [data-testid="stSidebar"] [data-testid="stExpander"] {{
        border: 1px solid {th["card_border"]};
        background-color: {th["sidebar_input_bg"]};
        border-radius: 8px;
        margin-bottom: 8px;
    }}
    [data-testid="stSidebar"] [data-testid="stExpander"] summary {{
        color: {th["text"]} !important;
    }}
    [data-testid="stSidebar"] [data-testid="stExpander"] summary span {{
        color: {th["text"]} !important;
    }}

    /* Sidebar buttons */
    [data-testid="stSidebar"] .stButton button,
    [data-testid="stSidebar"] .stDownloadButton button {{
        background-color: {th["btn_bg"]} !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }}
    [data-testid="stSidebar"] .stButton button,
    [data-testid="stSidebar"] .stButton button p,
    [data-testid="stSidebar"] .stButton button span,
    [data-testid="stSidebar"] .stDownloadButton button,
    [data-testid="stSidebar"] .stDownloadButton button p,
    [data-testid="stSidebar"] .stDownloadButton button span {{
        color: {th["btn_text"]} !important;
    }}
    [data-testid="stSidebar"] .stButton button:hover,
    [data-testid="stSidebar"] .stDownloadButton button:hover {{
        background-color: {th["btn_hover"]} !important;
    }}

    /* Download buttons (main area) */
    .stDownloadButton button {{
        white-space: nowrap !important;
        background-color: {th["card_bg"]} !important;
        border: 1.5px solid {th["card_border"]} !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }}
    .stDownloadButton button,
    .stDownloadButton button p,
    .stDownloadButton button span {{
        color: {th["text"]} !important;
    }}
    .stDownloadButton button:hover {{
        background-color: {th["btn_bg"]} !important;
        border-color: {th["btn_bg"]} !important;
    }}
    .stDownloadButton button:hover,
    .stDownloadButton button:hover p,
    .stDownloadButton button:hover span {{
        color: {th["btn_text"]} !important;
    }}

    /* File uploader */
    [data-testid="stFileUploaderDropzone"] * {{ color: #FFFFFF !important; }}
    [data-testid="stFileUploaderDropzone"] {{
        background-color: {th["sidebar_input_bg"]};
        border: 1px dashed {th["card_border"]};
        border-radius: 8px;
    }}

    /* Plotly chart cards */
    [data-testid="stPlotlyChart"] {{
        background-color: {th["card_bg"]};
        border: 1px solid {th["card_border"]};
        border-radius: 10px;
        padding: 1rem 1.2rem;
        box-shadow: {th["shadow"]};
    }}

    /* Styled HTML tables */
    .table-card {{
        background-color: {th["card_bg"]};
        border: 1px solid {th["card_border"]};
        border-radius: 10px;
        overflow: hidden;
        box-shadow: {th["shadow"]};
        margin: 8px 0 16px 0;
    }}
    .styled-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 0.88rem;
        font-family: Inter, -apple-system, sans-serif;
    }}
    .styled-table thead tr {{
        background-color: {th["table_header_bg"]};
    }}
    .styled-table th {{
        padding: 10px 14px;
        text-align: left;
        font-weight: 600;
        color: {th["text"]};
        border-bottom: 2px solid {th["card_border"]};
        white-space: nowrap;
    }}
    .styled-table td {{
        padding: 8px 14px;
        color: {th["text_secondary"]};
        border-bottom: 1px solid {th["card_border"]};
    }}
    .styled-table tbody tr {{
        background-color: {th["table_row"]};
    }}
    .styled-table tbody tr:nth-child(even) {{
        background-color: {th["table_row_alt"]};
    }}
    .styled-table tbody tr:hover {{
        background-color: {th["accent_light"]};
    }}

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background-color: {th["bg"]};
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 8px 8px 0 0;
        padding: 8px 20px;
        font-weight: 600;
        color: {th["text_secondary"]};
        background-color: {th["bg_secondary"]};
    }}
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{
        color: {th["accent"]};
        background-color: {th["card_bg"]};
        border-bottom: 2px solid {th["accent"]};
    }}
    .stTabs [data-baseweb="tab-panel"] {{
        background-color: {th["bg"]};
    }}

    /* Expander text */
    .streamlit-expanderHeader {{ color: {th["text"]} !important; }}
    .streamlit-expanderContent {{ color: {th["text_secondary"]} !important; }}
    [data-testid="stExpander"] summary span {{ color: {th["text"]} !important; }}
    [data-testid="stExpander"] {{ border-color: {th["card_border"]}; }}

    /* Sidebar input fields */
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] select,
    [data-testid="stSidebar"] textarea {{
        background-color: {th["sidebar_input_bg"]} !important;
        border: 1px solid {th["sidebar_input_border"]} !important;
        color: {th["text"]} !important;
    }}

    /* Radio buttons in sidebar */
    [data-testid="stSidebar"] .stRadio > div {{
        background-color: transparent;
    }}
    [data-testid="stSidebar"] .stRadio label span {{
        color: {th["text"]} !important;
    }}

    /* Metric containers */
    [data-testid="stMetricValue"] {{ color: {th["text"]} !important; }}
    [data-testid="stMetricLabel"] {{ color: {th["text_secondary"]} !important; }}

    /* Info/warning boxes */
    .stAlert {{ background-color: {th["card_bg"]}; border-color: {th["card_border"]}; }}
    .stAlert p {{ color: {th["text_secondary"]}; }}
</style>""", unsafe_allow_html=True)


def themed_layout(**kwargs):
    th = t()
    base = dict(
        template="none",
        title="",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, -apple-system, sans-serif", color=th["chart_text"], size=13),
        title_font=dict(color=th["text"], size=15),
        xaxis=dict(gridcolor=th["chart_grid"], zerolinecolor=th["chart_grid"],
                   tickfont=dict(color=th["chart_text"], size=12), title_font=dict(color=th["chart_text"])),
        yaxis=dict(gridcolor=th["chart_grid"], zerolinecolor=th["chart_grid"],
                   tickfont=dict(color=th["chart_text"], size=12), title_font=dict(color=th["chart_text"])),
        legend=dict(orientation="h", yanchor="top", y=-0.15, xanchor="center", x=0.5,
                    font=dict(color=th["chart_text"], size=12)),
        margin=dict(t=50, b=60, l=60, r=30),
    )
    base.update(kwargs)
    return base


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


# ──────────────────────────────────────────────
# Constants — Line-item keyword maps
# ──────────────────────────────────────────────

LINE_ITEM_KEYWORDS = {
    # Income Statement
    "revenue": ["revenue", "sales", "net sales", "total revenue", "net revenue",
                 "ingresos", "ventas", "ventas netas", "ingresos netos", "ingresos totales"],
    "cogs": ["cost of goods sold", "cost of sales", "cogs", "cost of revenue",
             "costo de ventas", "costo de los bienes vendidos", "costo de ingresos"],
    "gross_profit": ["gross profit", "gross margin", "utilidad bruta", "ganancia bruta", "margen bruto"],
    "sga": ["selling general", "sg&a", "sga", "operating expenses", "opex",
            "gastos de operacion", "gastos operativos", "gastos generales", "gastos de venta"],
    "da": ["depreciation", "amortization", "d&a", "depreciation and amortization",
           "depreciacion", "amortizacion", "depreciacion y amortizacion"],
    "ebitda": ["ebitda", "ebitda adjusted"],
    "ebit": ["ebit", "operating income", "operating profit",
             "utilidad operativa", "ganancia operativa", "ingreso operativo"],
    "interest_expense": ["interest expense", "interest", "finance cost", "financial expense",
                         "gastos financieros", "gasto de intereses", "intereses"],
    "ebt": ["income before tax", "ebt", "pre-tax income", "profit before tax",
            "utilidad antes de impuestos", "ganancia antes de impuestos"],
    "tax": ["income tax", "tax expense", "tax provision", "provision for income tax",
            "impuesto", "impuesto sobre la renta", "provision de impuestos", "gasto de impuestos"],
    "net_income": ["net income", "net profit", "net earnings", "profit for the period",
                   "utilidad neta", "ganancia neta", "resultado neto", "beneficio neto"],

    # Balance Sheet — Assets
    "cash": ["cash", "cash and equivalents", "cash & equivalents",
             "efectivo", "caja", "efectivo y equivalentes"],
    "accounts_receivable": ["accounts receivable", "receivables", "trade receivables", "a/r",
                            "cuentas por cobrar", "deudores comerciales"],
    "inventory": ["inventory", "inventories", "inventario", "inventarios"],
    "current_assets": ["total current assets", "current assets",
                       "activos corrientes", "activo circulante", "activos circulantes"],
    "ppe": ["property plant", "pp&e", "ppe", "fixed assets", "net fixed assets",
            "propiedad planta y equipo", "activos fijos", "activo fijo neto"],
    "total_assets": ["total assets", "activos totales", "total de activos", "total activo"],

    # Balance Sheet — Liabilities
    "accounts_payable": ["accounts payable", "payables", "trade payables", "a/p",
                         "cuentas por pagar", "proveedores"],
    "short_term_debt": ["short-term debt", "current portion of long-term debt",
                        "short term borrowings", "notes payable",
                        "deuda a corto plazo", "porcion corriente", "prestamos a corto plazo"],
    "current_liabilities": ["total current liabilities", "current liabilities",
                            "pasivos corrientes", "pasivo circulante", "pasivos circulantes"],
    "long_term_debt": ["long-term debt", "long term debt", "non-current borrowings",
                       "deuda a largo plazo", "prestamos a largo plazo"],
    "total_liabilities": ["total liabilities", "pasivos totales", "total de pasivos", "total pasivo"],
    "total_equity": ["total equity", "shareholders equity", "stockholders equity",
                     "book value", "net worth",
                     "patrimonio", "capital contable", "patrimonio neto", "patrimonio total"],

    # Cash Flow
    "cfo": ["cash from operations", "operating cash flow", "net cash from operating",
            "cash flow from operations", "flujo de efectivo operativo", "efectivo de operaciones"],
    "capex": ["capital expenditures", "capex", "purchases of property",
              "inversiones en activos", "gastos de capital"],
    "cfi": ["cash from investing", "investing cash flow", "net cash from investing",
            "flujo de efectivo de inversion", "efectivo de inversion"],
    "cff": ["cash from financing", "financing cash flow", "net cash from financing",
            "flujo de efectivo de financiamiento", "efectivo de financiamiento"],
    "fcf": ["free cash flow", "fcf", "flujo de caja libre"],
}

SHEET_NAME_KEYWORDS = {
    "income": ["income", "p&l", "profit", "loss", "pl", "estado de resultados",
               "resultados", "ganancias", "perdidas"],
    "balance": ["balance", "bs", "position", "situacion financiera", "balance general"],
    "cashflow": ["cash flow", "cashflow", "cf", "flujo", "efectivo"],
}

# ──────────────────────────────────────────────
# Sample data — Global Materials Corp
# ──────────────────────────────────────────────

def build_sample_data() -> dict[str, pd.DataFrame]:
    """5-year synthetic financials for Global Materials Corp (2020-2024)."""
    years = [2020, 2021, 2022, 2023, 2024]

    # Income Statement
    revenue = [80_000, 92_000, 105_000, 122_000, 140_000]
    cogs = [52_000, 59_800, 67_200, 79_300, 91_000]
    gross_profit = [r - c for r, c in zip(revenue, cogs)]
    sga = [14_400, 16_100, 18_400, 20_700, 23_800]
    da = [3_200, 3_500, 3_900, 4_300, 4_700]
    ebitda = [gp - s for gp, s in zip(gross_profit, sga)]
    ebit_val = [eb - d for eb, d in zip(ebitda, da)]
    interest = [1_800, 1_700, 1_600, 1_900, 2_100]
    ebt = [e - i for e, i in zip(ebit_val, interest)]
    tax = [int(e * 0.25) for e in ebt]
    net_income = [e - t for e, t in zip(ebt, tax)]

    income_df = pd.DataFrame({
        "Line Item": [
            "Revenue", "Cost of Goods Sold", "Gross Profit",
            "SG&A Expenses", "Depreciation & Amortization", "EBITDA",
            "Operating Income (EBIT)", "Interest Expense",
            "Income Before Tax", "Income Tax Expense", "Net Income",
        ],
        **{str(y): v for y, v in zip(years, zip(
            revenue, cogs, gross_profit, sga, da, ebitda, ebit_val, interest, ebt, tax, net_income
        ))}
    })

    # Balance Sheet
    cash_vals = [8_000, 10_200, 9_500, 12_800, 15_500]
    ar = [12_000, 13_800, 16_100, 18_300, 21_000]
    inv = [9_500, 10_800, 12_600, 14_200, 16_500]
    other_ca = [2_500, 2_800, 3_200, 3_500, 4_000]
    current_assets = [c + a + i + o for c, a, i, o in zip(cash_vals, ar, inv, other_ca)]
    ppe = [35_000, 38_500, 42_000, 48_000, 54_000]
    intangibles = [5_000, 4_800, 4_600, 4_400, 4_200]
    other_nca = [3_000, 3_200, 3_500, 3_800, 4_100]
    total_assets = [ca + p + ig + o for ca, p, ig, o in zip(current_assets, ppe, intangibles, other_nca)]

    ap = [7_500, 8_600, 10_000, 11_500, 13_200]
    std = [4_000, 3_500, 5_000, 4_200, 5_500]
    accrued = [3_500, 4_000, 4_500, 5_000, 5_800]
    current_liab = [a + s + ac for a, s, ac in zip(ap, std, accrued)]
    ltd = [18_000, 17_000, 19_000, 22_000, 24_000]
    other_ncl = [2_000, 2_200, 2_500, 2_800, 3_100]
    total_liab = [cl + l + o for cl, l, o in zip(current_liab, ltd, other_ncl)]
    total_equity = [ta - tl for ta, tl in zip(total_assets, total_liab)]

    bs_df = pd.DataFrame({
        "Line Item": [
            "Cash & Equivalents", "Accounts Receivable", "Inventory",
            "Other Current Assets", "Total Current Assets",
            "Property, Plant & Equipment", "Intangible Assets", "Other Non-Current Assets",
            "Total Assets",
            "Accounts Payable", "Short-Term Debt", "Accrued Liabilities",
            "Total Current Liabilities",
            "Long-Term Debt", "Other Non-Current Liabilities", "Total Liabilities",
            "Total Equity",
        ],
        **{str(y): v for y, v in zip(years, zip(
            cash_vals, ar, inv, other_ca, current_assets,
            ppe, intangibles, other_nca, total_assets,
            ap, std, accrued, current_liab, ltd, other_ncl, total_liab, total_equity,
        ))}
    })

    # Cash Flow
    cfo_vals = [9_600, 11_500, 12_800, 14_200, 16_800]
    capex_vals = [-6_000, -7_200, -7_800, -9_500, -10_500]
    other_inv = [-500, -300, -400, -600, -700]
    cfi_vals = [c + o for c, o in zip(capex_vals, other_inv)]
    debt_issued = [0, 0, 3_000, 4_000, 3_500]
    debt_repaid = [-2_000, -2_500, -1_500, -1_000, -1_500]
    dividends = [-1_500, -1_800, -2_000, -2_200, [-2_500][0]]
    cff_vals = [di + dr + dv for di, dr, dv in zip(debt_issued, debt_repaid, dividends)]
    net_change = [o + i + f for o, i, f in zip(cfo_vals, cfi_vals, cff_vals)]
    fcf_vals = [o + c for o, c in zip(cfo_vals, capex_vals)]

    cf_df = pd.DataFrame({
        "Line Item": [
            "Cash from Operations", "Capital Expenditures", "Other Investing",
            "Cash from Investing", "Debt Issued", "Debt Repaid", "Dividends Paid",
            "Cash from Financing", "Net Change in Cash", "Free Cash Flow",
        ],
        **{str(y): v for y, v in zip(years, zip(
            cfo_vals, capex_vals, other_inv, cfi_vals,
            debt_issued, debt_repaid, dividends, cff_vals, net_change, fcf_vals,
        ))}
    })

    return {"income": income_df, "balance": bs_df, "cashflow": cf_df}


# ──────────────────────────────────────────────
# Fuzzy matching helpers
# ──────────────────────────────────────────────

def match_sheet_type(sheet_name: str) -> str | None:
    """Return 'income', 'balance', or 'cashflow' if the sheet name matches."""
    name_lower = sheet_name.lower().strip()
    best_type, best_score = None, 0
    for stype, keywords in SHEET_NAME_KEYWORDS.items():
        for kw in keywords:
            score = fuzz.partial_ratio(name_lower, kw)
            if score > best_score:
                best_score = score
                best_type = stype
    return best_type if best_score >= 70 else None


def match_line_item(text: str) -> str | None:
    """Match a row label to a canonical line-item key."""
    text_lower = str(text).lower().strip()
    if not text_lower or text_lower == "nan":
        return None
    best_key, best_score = None, 0
    for key, keywords in LINE_ITEM_KEYWORDS.items():
        for kw in keywords:
            # Use token_sort_ratio for better whole-phrase matching
            score = fuzz.token_sort_ratio(text_lower, kw)
            # Boost exact containment
            if kw in text_lower or text_lower in kw:
                score = max(score, 95)
            if score > best_score:
                best_score = score
                best_key = key
    return best_key if best_score >= 65 else None


def parse_uploaded_file(uploaded_file) -> dict[str, pd.DataFrame] | None:
    """Parse an uploaded Excel file into the standard 3-statement dict."""
    try:
        xls = pd.ExcelFile(uploaded_file)
    except Exception:
        st.error("Could not read the uploaded file. Please upload a valid .xlsx file.")
        return None

    sheets = {}
    for name in xls.sheet_names:
        stype = match_sheet_type(name)
        if stype and stype not in sheets:
            df = pd.read_excel(xls, sheet_name=name)
            # Ensure first column is labelled "Line Item"
            first_col = df.columns[0]
            if first_col != "Line Item":
                df = df.rename(columns={first_col: "Line Item"})
            sheets[stype] = df

    if not sheets:
        st.error("No recognized statement tabs found. Name sheets as Income/P&L, Balance Sheet, Cash Flow, etc.")
        return None

    return sheets


# ──────────────────────────────────────────────
# Data extraction — pull values from DataFrames
# ──────────────────────────────────────────────

def extract_item(df: pd.DataFrame, item_key: str) -> pd.Series | None:
    """Get the numeric row for a canonical line-item key from a DataFrame.

    For 'total' line items, prefers rows containing 'total' in the label.
    For non-total items, returns the first match.
    """
    if df is None:
        return None
    year_cols = [c for c in df.columns if c != "Line Item"]
    is_total_key = item_key.startswith("total_") or item_key in (
        "current_assets", "current_liabilities",
    )
    best_row = None
    for _, row in df.iterrows():
        matched = match_line_item(row["Line Item"])
        if matched == item_key:
            label_lower = str(row["Line Item"]).lower()
            if is_total_key and "total" in label_lower:
                # Exact total match — use this one
                vals = pd.to_numeric(row[year_cols], errors="coerce")
                vals.index = year_cols
                return vals
            if best_row is None:
                best_row = row
    if best_row is not None:
        vals = pd.to_numeric(best_row[year_cols], errors="coerce")
        vals.index = year_cols
        return vals
    return None


def safe_div(num, den):
    """Element-wise safe division returning NaN where denominator is zero/NaN."""
    idx = num.index if isinstance(num, pd.Series) else (den.index if isinstance(den, pd.Series) else None)
    num_arr = np.asarray(num, dtype=float)
    den_arr = np.asarray(den, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        result = np.where((den_arr == 0) | np.isnan(den_arr), np.nan, num_arr / den_arr)
    if idx is not None:
        return pd.Series(result, index=idx)
    return result


class FinancialData:
    """Container that extracts all line items from the 3-statement dict."""

    def __init__(self, sheets: dict[str, pd.DataFrame]):
        self.sheets = sheets
        self.income = sheets.get("income")
        self.balance = sheets.get("balance")
        self.cashflow = sheets.get("cashflow")

        # Determine year columns
        ref_df = self.income if self.income is not None else (self.balance or self.cashflow)
        self.years = [c for c in ref_df.columns if c != "Line Item"] if ref_df is not None else []

        # Extract all items
        self._items: dict[str, pd.Series | None] = {}
        for key in LINE_ITEM_KEYWORDS:
            for df in [self.income, self.balance, self.cashflow]:
                val = extract_item(df, key)
                if val is not None:
                    self._items[key] = val
                    break
            else:
                self._items[key] = None

        # Derived items
        self._derive()

    def get(self, key: str) -> pd.Series | None:
        return self._items.get(key)

    def latest(self, key: str) -> float | None:
        s = self.get(key)
        if s is None:
            return None
        val = s.iloc[-1]
        return val if not np.isnan(val) else None

    def prev(self, key: str) -> float | None:
        s = self.get(key)
        if s is None or len(s) < 2:
            return None
        val = s.iloc[-2]
        return val if not np.isnan(val) else None

    def _derive(self):
        """Compute items that may not be explicit in the data."""
        rev = self.get("revenue")
        cogs = self.get("cogs")
        gp = self.get("gross_profit")
        sga = self.get("sga")
        da = self.get("da")
        ebit = self.get("ebit")
        ebitda = self.get("ebitda")
        ni = self.get("net_income")

        # Gross Profit
        if gp is None and rev is not None and cogs is not None:
            self._items["gross_profit"] = rev - cogs

        # EBIT from gross profit - SGA - D&A
        if ebit is None:
            gp2 = self.get("gross_profit")
            if gp2 is not None and sga is not None:
                computed = gp2 - sga
                if da is not None:
                    computed = computed - da
                self._items["ebit"] = computed

        # EBITDA
        if ebitda is None:
            ebit2 = self.get("ebit")
            if ebit2 is not None:
                if da is not None:
                    self._items["ebitda"] = ebit2 + da
                else:
                    self._items["ebitda"] = ebit2

        # Total Debt
        std = self.get("short_term_debt")
        ltd = self.get("long_term_debt")
        if std is not None and ltd is not None:
            self._items["total_debt"] = std + ltd
        elif ltd is not None:
            self._items["total_debt"] = ltd
        elif std is not None:
            self._items["total_debt"] = std

        # FCF
        if self.get("fcf") is None:
            cfo = self.get("cfo")
            capex = self.get("capex")
            if cfo is not None and capex is not None:
                self._items["fcf"] = cfo + capex  # capex is negative

        # Invested capital
        eq = self.get("total_equity")
        td = self.get("total_debt")
        cash = self.get("cash")
        if eq is not None and td is not None:
            ic = eq + td
            if cash is not None:
                ic = ic - cash
            self._items["invested_capital"] = ic

    # ── Ratios ──

    def gross_margin(self):
        return safe_div(self.get("gross_profit"), self.get("revenue"))

    def ebitda_margin(self):
        return safe_div(self.get("ebitda"), self.get("revenue"))

    def net_margin(self):
        return safe_div(self.get("net_income"), self.get("revenue"))

    def roe(self):
        return safe_div(self.get("net_income"), self.get("total_equity"))

    def roa(self):
        return safe_div(self.get("net_income"), self.get("total_assets"))

    def roic(self):
        ebit = self.get("ebit")
        tax_rate = 0.25
        if ebit is not None:
            nopat = ebit * (1 - tax_rate)
            return safe_div(nopat, self.get("invested_capital"))
        return None

    def current_ratio(self):
        return safe_div(self.get("current_assets"), self.get("current_liabilities"))

    def quick_ratio(self):
        ca = self.get("current_assets")
        inv = self.get("inventory")
        cl = self.get("current_liabilities")
        if ca is not None and cl is not None:
            numerator = ca - inv if inv is not None else ca
            return safe_div(numerator, cl)
        return None

    def de_ratio(self):
        return safe_div(self.get("total_debt"), self.get("total_equity"))

    def debt_to_ebitda(self):
        return safe_div(self.get("total_debt"), self.get("ebitda"))

    def interest_coverage(self):
        return safe_div(self.get("ebit"), self.get("interest_expense"))

    def dso(self):
        return safe_div(self.get("accounts_receivable"), self.get("revenue")) * 365

    def dpo(self):
        return safe_div(self.get("accounts_payable"), self.get("cogs")) * 365

    def dio(self):
        return safe_div(self.get("inventory"), self.get("cogs")) * 365

    def ccc(self):
        dso = self.dso()
        dio = self.dio()
        dpo = self.dpo()
        if dso is not None and dio is not None and dpo is not None:
            return dso + dio - dpo
        return None

    def revenue_growth(self):
        rev = self.get("revenue")
        if rev is not None and len(rev) > 1:
            return rev.pct_change()
        return None

    def data_completeness(self) -> float:
        """% of key items that are available."""
        key_items = [
            "revenue", "cogs", "gross_profit", "ebit", "net_income",
            "total_assets", "total_equity", "current_assets", "current_liabilities",
            "cash", "total_debt",
        ]
        found = sum(1 for k in key_items if self.get(k) is not None)
        return found / len(key_items)


# ──────────────────────────────────────────────
# Health Scoring
# ──────────────────────────────────────────────

def score_profitability(fd: FinancialData) -> float:
    """Score 1-5 based on margins and returns."""
    scores = []
    gm = fd.latest("gross_profit")
    rev = fd.latest("revenue")
    if gm is not None and rev and rev > 0:
        gm_pct = gm / rev
        if gm_pct >= 0.40:
            scores.append(5)
        elif gm_pct >= 0.30:
            scores.append(4)
        elif gm_pct >= 0.20:
            scores.append(3)
        elif gm_pct >= 0.10:
            scores.append(2)
        else:
            scores.append(1)

    nm = fd.net_margin()
    if nm is not None:
        latest_nm = nm.iloc[-1] if not np.isnan(nm.iloc[-1]) else None
        if latest_nm is not None:
            if latest_nm >= 0.15:
                scores.append(5)
            elif latest_nm >= 0.08:
                scores.append(4)
            elif latest_nm >= 0.03:
                scores.append(3)
            elif latest_nm >= 0:
                scores.append(2)
            else:
                scores.append(1)

    roe = fd.roe()
    if roe is not None:
        latest_roe = roe.iloc[-1] if not np.isnan(roe.iloc[-1]) else None
        if latest_roe is not None:
            if latest_roe >= 0.20:
                scores.append(5)
            elif latest_roe >= 0.12:
                scores.append(4)
            elif latest_roe >= 0.06:
                scores.append(3)
            elif latest_roe >= 0:
                scores.append(2)
            else:
                scores.append(1)

    return np.mean(scores) if scores else 3.0


def score_liquidity(fd: FinancialData) -> float:
    scores = []
    cr = fd.current_ratio()
    if cr is not None:
        v = cr.iloc[-1] if not np.isnan(cr.iloc[-1]) else None
        if v is not None:
            if v >= 2.0:
                scores.append(5)
            elif v >= 1.5:
                scores.append(4)
            elif v >= 1.2:
                scores.append(3)
            elif v >= 1.0:
                scores.append(2)
            else:
                scores.append(1)

    qr = fd.quick_ratio()
    if qr is not None:
        v = qr.iloc[-1] if not np.isnan(qr.iloc[-1]) else None
        if v is not None:
            if v >= 1.5:
                scores.append(5)
            elif v >= 1.0:
                scores.append(4)
            elif v >= 0.7:
                scores.append(3)
            elif v >= 0.5:
                scores.append(2)
            else:
                scores.append(1)

    return np.mean(scores) if scores else 3.0


def score_leverage(fd: FinancialData) -> float:
    scores = []
    de = fd.de_ratio()
    if de is not None:
        v = de.iloc[-1] if not np.isnan(de.iloc[-1]) else None
        if v is not None:
            if v <= 0.3:
                scores.append(5)
            elif v <= 0.7:
                scores.append(4)
            elif v <= 1.5:
                scores.append(3)
            elif v <= 3.0:
                scores.append(2)
            else:
                scores.append(1)

    dte = fd.debt_to_ebitda()
    if dte is not None:
        v = dte.iloc[-1] if not np.isnan(dte.iloc[-1]) else None
        if v is not None:
            if v <= 1.0:
                scores.append(5)
            elif v <= 2.0:
                scores.append(4)
            elif v <= 3.5:
                scores.append(3)
            elif v <= 5.0:
                scores.append(2)
            else:
                scores.append(1)

    ic = fd.interest_coverage()
    if ic is not None:
        v = ic.iloc[-1] if not np.isnan(ic.iloc[-1]) else None
        if v is not None:
            if v >= 8:
                scores.append(5)
            elif v >= 4:
                scores.append(4)
            elif v >= 2:
                scores.append(3)
            elif v >= 1:
                scores.append(2)
            else:
                scores.append(1)

    return np.mean(scores) if scores else 3.0


def score_efficiency(fd: FinancialData) -> float:
    scores = []
    ccc = fd.ccc()
    if ccc is not None:
        v = ccc.iloc[-1] if not np.isnan(ccc.iloc[-1]) else None
        if v is not None:
            if v <= 30:
                scores.append(5)
            elif v <= 60:
                scores.append(4)
            elif v <= 90:
                scores.append(3)
            elif v <= 120:
                scores.append(2)
            else:
                scores.append(1)

    roa = fd.roa()
    if roa is not None:
        v = roa.iloc[-1] if not np.isnan(roa.iloc[-1]) else None
        if v is not None:
            if v >= 0.10:
                scores.append(5)
            elif v >= 0.06:
                scores.append(4)
            elif v >= 0.03:
                scores.append(3)
            elif v >= 0:
                scores.append(2)
            else:
                scores.append(1)

    return np.mean(scores) if scores else 3.0


def score_growth(fd: FinancialData) -> float:
    rg = fd.revenue_growth()
    if rg is None:
        return 3.0
    # Average growth over the period
    avg = rg.dropna().mean()
    if avg >= 0.20:
        return 5.0
    elif avg >= 0.12:
        return 4.0
    elif avg >= 0.05:
        return 3.0
    elif avg >= 0:
        return 2.0
    else:
        return 1.0


def compute_health(fd: FinancialData) -> dict:
    cats = {
        "Profitability": score_profitability(fd),
        "Liquidity": score_liquidity(fd),
        "Leverage": score_leverage(fd),
        "Efficiency": score_efficiency(fd),
        "Growth": score_growth(fd),
    }
    weights = {"Profitability": 0.25, "Liquidity": 0.20, "Leverage": 0.20, "Efficiency": 0.15, "Growth": 0.20}
    overall = sum(cats[k] * weights[k] for k in cats)
    return {"categories": cats, "overall": overall}


def get_critical_flags(fd: FinancialData) -> list[dict]:
    """Return list of {level: 'critical'|'warning'|'ok', msg: str}."""
    flags = []

    # Negative equity
    eq = fd.latest("total_equity")
    if eq is not None and eq < 0:
        flags.append({"level": "critical", "msg": f"Negative equity: ${eq:,.0f}K"})

    # Declining margins 3yr
    nm = fd.net_margin()
    if nm is not None and len(nm) >= 3:
        last3 = nm.iloc[-3:]
        if all(last3.iloc[i] > last3.iloc[i + 1] for i in range(len(last3) - 1)):
            flags.append({"level": "warning", "msg": "Net margin declining for 3 consecutive years"})

    # Leverage > 4x
    dte = fd.debt_to_ebitda()
    if dte is not None:
        v = dte.iloc[-1]
        if not np.isnan(v) and v > 4.0:
            flags.append({"level": "critical", "msg": f"Debt/EBITDA = {v:.1f}x (above 4.0x threshold)"})

    # Current ratio < 1
    cr = fd.current_ratio()
    if cr is not None:
        v = cr.iloc[-1]
        if not np.isnan(v) and v < 1.0:
            flags.append({"level": "critical", "msg": f"Current ratio = {v:.2f}x (below 1.0x)"})

    # Negative net income
    ni = fd.latest("net_income")
    if ni is not None and ni < 0:
        flags.append({"level": "critical", "msg": f"Net loss: ${ni:,.0f}K"})

    # Revenue decline
    rg = fd.revenue_growth()
    if rg is not None:
        latest_g = rg.iloc[-1]
        if not np.isnan(latest_g) and latest_g < 0:
            flags.append({"level": "warning", "msg": f"Revenue declined {latest_g:.1%} year-over-year"})

    # Interest coverage < 2
    ic = fd.interest_coverage()
    if ic is not None:
        v = ic.iloc[-1]
        if not np.isnan(v) and v < 2.0:
            flags.append({"level": "warning", "msg": f"Interest coverage = {v:.1f}x (below 2.0x)"})

    if not flags:
        flags.append({"level": "ok", "msg": "No critical issues detected"})

    return flags


# ──────────────────────────────────────────────
# Formatting helpers
# ──────────────────────────────────────────────

def fmt_k(val, prefix="$", suffix="K"):
    """Format value in thousands."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    return f"{prefix}{val:,.0f}{suffix}"


def fmt_m(val):
    """Format value (in thousands) as millions."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    return f"${val / 1_000:,.1f}M"


def fmt_pct(val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    return f"{val:.1%}"


def fmt_x(val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    return f"{val:.2f}x"


def fmt_days(val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    return f"{val:.0f} days"


def delta_html(current, previous, pct=False, invert=False):
    """HTML for YoY delta arrow."""
    if current is None or previous is None:
        return '<span class="delta-neutral">--</span>'
    if isinstance(current, float) and np.isnan(current):
        return '<span class="delta-neutral">--</span>'
    if isinstance(previous, float) and np.isnan(previous):
        return '<span class="delta-neutral">--</span>'
    if previous == 0:
        return '<span class="delta-neutral">--</span>'
    change = (current - previous) / abs(previous)
    positive = change >= 0
    if invert:
        positive = not positive
    arrow = "&#9650;" if change >= 0 else "&#9660;"
    css = "delta-pos" if positive else "delta-neg"
    if pct:
        return f'<span class="{css}">{arrow} {abs(change):.1%}</span>'
    return f'<span class="{css}">{arrow} {abs(change):.1%}</span>'


def kpi_card_html(label, value_str, delta_str):
    return f"""
    <div class="kpi-card">
        <div class="label">{label}</div>
        <div class="value">{value_str}</div>
        {delta_str}
    </div>
    """


# ──────────────────────────────────────────────
# Chart builders
# ──────────────────────────────────────────────

COLORS = {
    "blue": "#2563eb",
    "blue_light": "#93c5fd",
    "green": "#16a34a",
    "red": "#dc2626",
    "orange": "#ea580c",
    "gray": "#94a3b8",
    "purple": "#7c3aed",
    "teal": "#0d9488",
}


def chart_revenue_profitability(fd: FinancialData):
    rev = fd.get("revenue")
    gm = fd.gross_margin()
    em = fd.ebitda_margin()
    nm = fd.net_margin()
    if rev is None:
        return None

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=fd.years, y=rev.values, name="Revenue ($K)",
               marker_color=COLORS["blue_light"], opacity=0.8),
        secondary_y=False,
    )
    if gm is not None:
        fig.add_trace(
            go.Scatter(x=fd.years, y=gm * 100, name="Gross Margin %",
                       line=dict(color=COLORS["green"], width=2.5), mode="lines+markers"),
            secondary_y=True,
        )
    if em is not None:
        fig.add_trace(
            go.Scatter(x=fd.years, y=em * 100, name="EBITDA Margin %",
                       line=dict(color=COLORS["blue"], width=2.5), mode="lines+markers"),
            secondary_y=True,
        )
    if nm is not None:
        fig.add_trace(
            go.Scatter(x=fd.years, y=nm * 100, name="Net Margin %",
                       line=dict(color=COLORS["purple"], width=2.5), mode="lines+markers"),
            secondary_y=True,
        )

    fig.update_layout(
        **themed_layout(title="Revenue & Profitability Trends"),
        height=420,
    )
    fig.update_yaxes(title_text="Revenue ($K)", secondary_y=False)
    fig.update_yaxes(title_text="Margin (%)", secondary_y=True)
    return fig


def chart_margin_trends(fd: FinancialData):
    data = {}
    for name, fn in [("Gross Margin", fd.gross_margin), ("EBITDA Margin", fd.ebitda_margin),
                     ("Net Margin", fd.net_margin)]:
        val = fn()
        if val is not None:
            data[name] = val * 100
    if not data:
        return None
    fig = go.Figure()
    colors = [COLORS["green"], COLORS["blue"], COLORS["purple"]]
    for i, (name, vals) in enumerate(data.items()):
        fig.add_trace(go.Scatter(
            x=fd.years, y=vals.values, name=name,
            mode="lines+markers", line=dict(color=colors[i % len(colors)], width=2.5),
        ))
    fig.update_layout(**themed_layout(title="Margin Trends (%)"), height=380,
                      yaxis_title="Margin (%)")
    return fig


def chart_returns(fd: FinancialData):
    data = {}
    for name, fn in [("ROE", fd.roe), ("ROA", fd.roa), ("ROIC", fd.roic)]:
        val = fn()
        if val is not None:
            data[name] = val * 100
    if not data:
        return None
    fig = go.Figure()
    colors = [COLORS["blue"], COLORS["teal"], COLORS["orange"]]
    for i, (name, vals) in enumerate(data.items()):
        fig.add_trace(go.Scatter(
            x=fd.years, y=vals.values, name=name,
            mode="lines+markers", line=dict(color=colors[i % len(colors)], width=2.5),
        ))
    fig.update_layout(**themed_layout(title="Return Metrics (%)"), height=380,
                      yaxis_title="Return (%)")
    return fig


def chart_waterfall(fd: FinancialData):
    """Revenue to Net Income waterfall for the latest year."""
    rev = fd.latest("revenue")
    cogs = fd.latest("cogs")
    sga_val = fd.latest("sga")
    da_val = fd.latest("da")
    interest = fd.latest("interest_expense")
    tax = fd.latest("tax")
    ni = fd.latest("net_income")

    if rev is None or ni is None:
        return None

    measures = ["absolute"]
    labels = ["Revenue"]
    values = [rev]

    if cogs is not None:
        measures.append("relative")
        labels.append("COGS")
        values.append(-abs(cogs))

    if sga_val is not None:
        measures.append("relative")
        labels.append("SG&A")
        values.append(-abs(sga_val))

    if da_val is not None:
        measures.append("relative")
        labels.append("D&A")
        values.append(-abs(da_val))

    if interest is not None:
        measures.append("relative")
        labels.append("Interest")
        values.append(-abs(interest))

    if tax is not None:
        measures.append("relative")
        labels.append("Taxes")
        values.append(-abs(tax))

    measures.append("total")
    labels.append("Net Income")
    values.append(ni)

    th = t()
    fig = go.Figure(go.Waterfall(
        name="", orientation="v",
        measure=measures,
        x=labels,
        y=values,
        connector={"line": {"color": th["card_border"], "width": 1.5}},
        increasing={"marker": {"color": COLORS["green"]}},
        decreasing={"marker": {"color": COLORS["red"]}},
        totals={"marker": {"color": COLORS["blue"]}},
        textposition="outside",
        text=[f"${v:,.0f}K" if m == "absolute" or m == "total" else f"-${abs(v):,.0f}K"
              for v, m in zip(values, measures)],
    ))
    fig.update_layout(**themed_layout(title=f"Revenue to Net Income Bridge ({fd.years[-1]})"),
                      height=440, showlegend=False)
    return fig


def chart_liquidity(fd: FinancialData):
    data = {}
    for name, fn in [("Current Ratio", fd.current_ratio), ("Quick Ratio", fd.quick_ratio)]:
        val = fn()
        if val is not None:
            data[name] = val
    if not data:
        return None
    fig = go.Figure()
    colors = [COLORS["blue"], COLORS["teal"]]
    for i, (name, vals) in enumerate(data.items()):
        fig.add_trace(go.Scatter(
            x=fd.years, y=vals.values, name=name,
            mode="lines+markers", line=dict(color=colors[i], width=2.5),
        ))
    fig.add_hline(y=1.0, line_dash="dash", line_color=COLORS["red"], opacity=0.5,
                  annotation_text="Minimum (1.0x)")
    fig.update_layout(**themed_layout(title="Liquidity Ratios"), height=380, yaxis_title="Ratio (x)")
    return fig


def chart_leverage(fd: FinancialData):
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    de = fd.de_ratio()
    dte = fd.debt_to_ebitda()
    ic = fd.interest_coverage()

    if de is not None:
        fig.add_trace(go.Scatter(x=fd.years, y=de.values, name="D/E",
                                 line=dict(color=COLORS["blue"], width=2.5), mode="lines+markers"),
                      secondary_y=False)
    if dte is not None:
        fig.add_trace(go.Scatter(x=fd.years, y=dte.values, name="Debt/EBITDA",
                                 line=dict(color=COLORS["orange"], width=2.5), mode="lines+markers"),
                      secondary_y=False)
    if ic is not None:
        fig.add_trace(go.Scatter(x=fd.years, y=ic.values, name="Interest Coverage",
                                 line=dict(color=COLORS["green"], width=2.5, dash="dot"),
                                 mode="lines+markers"),
                      secondary_y=True)

    fig.update_layout(**themed_layout(title="Leverage Metrics"), height=380)
    fig.update_yaxes(title_text="Ratio (x)", secondary_y=False)
    fig.update_yaxes(title_text="Coverage (x)", secondary_y=True)
    return fig


def chart_working_capital(fd: FinancialData):
    data = {}
    for name, fn in [("DSO", fd.dso), ("DPO", fd.dpo), ("DIO", fd.dio), ("CCC", fd.ccc)]:
        val = fn()
        if val is not None:
            data[name] = val
    if not data:
        return None
    fig = go.Figure()
    colors = [COLORS["blue"], COLORS["green"], COLORS["orange"], COLORS["purple"]]
    for i, (name, vals) in enumerate(data.items()):
        fig.add_trace(go.Scatter(
            x=fd.years, y=vals.values, name=name,
            mode="lines+markers", line=dict(color=colors[i % len(colors)], width=2.5),
        ))
    fig.update_layout(**themed_layout(title="Working Capital Cycle (Days)"), height=380,
                      yaxis_title="Days")
    return fig


def chart_radar(health: dict):
    th = t()
    cats = health["categories"]
    labels = list(cats.keys())
    values = list(cats.values())
    # Close the polygon
    labels_closed = labels + [labels[0]]
    values_closed = values + [values[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed, theta=labels_closed, fill="toself",
        fillcolor="rgba(37,99,235,0.15)", line_color=COLORS["blue"], line_width=2.5,
        marker=dict(size=8, color=COLORS["blue"]),
    ))
    layout = themed_layout(title="Financial Health Radar")
    layout["margin"] = dict(t=50, b=40, l=40, r=40)
    fig.update_layout(
        **layout,
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 5], tickvals=[1, 2, 3, 4, 5],
                            gridcolor=th["chart_grid"],
                            tickfont=dict(color=th["chart_text"], size=11)),
            angularaxis=dict(gridcolor=th["chart_grid"],
                             tickfont=dict(color=th["text"], size=13)),
        ),
        height=380,
        showlegend=False,
    )
    return fig


def chart_gauge(score: float):
    th = t()
    if score >= 4.0:
        color = COLORS["green"]
    elif score >= 3.0:
        color = "#65a30d"
    elif score >= 2.0:
        color = "#ca8a04"
    else:
        color = COLORS["red"]

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"suffix": " / 5.0", "font": {"size": 32, "color": th["text"]}},
        gauge={
            "axis": {"range": [0, 5], "tickwidth": 1, "tickcolor": th["text_secondary"],
                     "tickfont": {"color": th["chart_text"], "size": 12}},
            "bar": {"color": color, "thickness": 0.3},
            "bgcolor": th["bg_secondary"],
            "steps": [
                {"range": [0, 1], "color": "#fee2e2"},
                {"range": [1, 2], "color": "#fed7aa"},
                {"range": [2, 3], "color": "#fef9c3"},
                {"range": [3, 4], "color": "#d9f99d"},
                {"range": [4, 5], "color": "#bbf7d0"},
            ],
        },
    ))
    gauge_layout = themed_layout()
    gauge_layout.pop("margin", None)
    fig.update_layout(
        **gauge_layout,
        height=280,
        margin=dict(l=30, r=30, t=30, b=10),
    )
    return fig


# ──────────────────────────────────────────────
# Export
# ──────────────────────────────────────────────

def build_export(fd: FinancialData, health: dict) -> bytes:
    """Build Excel workbook with analysis results."""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        # Raw statements
        for key, label in [("income", "Income Statement"), ("balance", "Balance Sheet"),
                           ("cashflow", "Cash Flow")]:
            df = fd.sheets.get(key)
            if df is not None:
                df.to_excel(writer, sheet_name=label, index=False)

        # Ratios
        ratio_rows = []
        ratio_fns = [
            ("Gross Margin", fd.gross_margin), ("EBITDA Margin", fd.ebitda_margin),
            ("Net Margin", fd.net_margin), ("ROE", fd.roe), ("ROA", fd.roa),
            ("ROIC", fd.roic), ("Current Ratio", fd.current_ratio),
            ("Quick Ratio", fd.quick_ratio), ("D/E Ratio", fd.de_ratio),
            ("Debt/EBITDA", fd.debt_to_ebitda), ("Interest Coverage", fd.interest_coverage),
            ("DSO", fd.dso), ("DPO", fd.dpo), ("DIO", fd.dio), ("CCC", fd.ccc),
        ]
        for name, fn in ratio_fns:
            val = fn()
            if val is not None:
                row = {"Ratio": name}
                for y, v in zip(fd.years, val.values):
                    row[y] = v
                ratio_rows.append(row)
        if ratio_rows:
            pd.DataFrame(ratio_rows).to_excel(writer, sheet_name="Ratios", index=False)

        # Health Score
        health_rows = [{"Category": k, "Score": v} for k, v in health["categories"].items()]
        health_rows.append({"Category": "OVERALL", "Score": health["overall"]})
        pd.DataFrame(health_rows).to_excel(writer, sheet_name="Health Score", index=False)

    return output.getvalue()


# ──────────────────────────────────────────────
# Main App
# ──────────────────────────────────────────────

def main():
    inject_css()

    # Sidebar
    with st.sidebar:
        st.radio("Theme", ["dark", "light"],
                 index=0 if st.session_state.theme == "dark" else 1,
                 key="theme_toggle",
                 on_change=lambda: setattr(st.session_state, "theme", st.session_state.theme_toggle),
                 horizontal=True)
        st.markdown("---")

        with st.expander("Data Source", expanded=True):
            data_source = st.radio("Select source", ["Sample: Global Materials Corp", "Upload Excel File"],
                                   index=0, label_visibility="collapsed")

            sheets = None
            company_name = "Global Materials Corp"

            if data_source == "Upload Excel File":
                uploaded = st.file_uploader("Upload .xlsx file", type=["xlsx"])
                if uploaded:
                    sheets = parse_uploaded_file(uploaded)
                    company_name = uploaded.name.replace(".xlsx", "").replace(".XLSX", "")
                else:
                    st.info("Upload an Excel file with Income Statement, Balance Sheet, and Cash Flow tabs.")
            else:
                sheets = build_sample_data()

        st.markdown("---")
        th = t()
        st.markdown(
            f'<p style="font-size:0.75rem;color:{th["text_muted"]};">Built by Juan Mendez<br>'
            f'Financial Analyst & Python Developer</p>',
            unsafe_allow_html=True,
        )

    if sheets is None:
        st.markdown(
            '<div class="main-header"><h1>Financial Statement Analyzer</h1>'
            '<p>Select a data source in the sidebar to begin.</p></div>',
            unsafe_allow_html=True,
        )
        return

    fd = FinancialData(sheets)
    health = compute_health(fd)
    th = t()

    st.markdown(
        f'<div class="main-header"><h1>{company_name}</h1>'
        f'<p>{len(fd.years)}-Year Financial Analysis &nbsp;|&nbsp; '
        f'Data Completeness: <strong>{fd.data_completeness():.0%}</strong></p></div>',
        unsafe_allow_html=True,
    )

    # Export button
    excel_bytes = build_export(fd, health)
    st.download_button(
        label="Download Analysis (Excel)",
        data=excel_bytes,
        file_name=f"{company_name.replace(' ', '_')}_analysis.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    # Tabs
    tab_health, tab_overview, tab_profit, tab_liquidity = st.tabs(
        ["Health Score", "Overview", "Profitability", "Liquidity & Leverage"]
    )

    # ── Overview Tab ──
    with tab_overview:
        st.markdown('<div class="section-header">Key Performance Indicators</div>',
                    unsafe_allow_html=True)

        kpis = [
            ("Revenue", fmt_m(fd.latest("revenue")),
             delta_html(fd.latest("revenue"), fd.prev("revenue"))),
            ("EBITDA", fmt_m(fd.latest("ebitda")),
             delta_html(fd.latest("ebitda"), fd.prev("ebitda"))),
            ("Net Income", fmt_m(fd.latest("net_income")),
             delta_html(fd.latest("net_income"), fd.prev("net_income"))),
            ("Total Assets", fmt_m(fd.latest("total_assets")),
             delta_html(fd.latest("total_assets"), fd.prev("total_assets"))),
            ("Total Debt", fmt_m(fd.latest("total_debt")),
             delta_html(fd.latest("total_debt"), fd.prev("total_debt"), invert=True)),
            ("Equity", fmt_m(fd.latest("total_equity")),
             delta_html(fd.latest("total_equity"), fd.prev("total_equity"))),
        ]

        cols = st.columns(6)
        for i, (label, val, delta) in enumerate(kpis):
            with cols[i]:
                st.markdown(kpi_card_html(label, val, delta), unsafe_allow_html=True)

        st.markdown("")

        fig = chart_revenue_profitability(fd)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

        # Key highlights
        st.markdown('<div class="section-header">Key Financial Highlights</div>',
                    unsafe_allow_html=True)

        highlights = []
        rg = fd.revenue_growth()
        if rg is not None:
            cagr_years = len(fd.years) - 1
            first_rev = fd.get("revenue").iloc[0]
            last_rev = fd.get("revenue").iloc[-1]
            if first_rev > 0 and cagr_years > 0:
                cagr = (last_rev / first_rev) ** (1 / cagr_years) - 1
                highlights.append(f"Revenue CAGR of **{cagr:.1%}** over {cagr_years} years "
                                  f"(${first_rev / 1000:.0f}M to ${last_rev / 1000:.0f}M)")

        em = fd.ebitda_margin()
        if em is not None:
            highlights.append(f"EBITDA margin of **{em.iloc[-1]:.1%}** in {fd.years[-1]}")

        ni = fd.latest("net_income")
        rev_l = fd.latest("revenue")
        if ni is not None and rev_l:
            highlights.append(f"Net income of **${ni / 1000:.1f}M** on **${rev_l / 1000:.1f}M** revenue")

        fcf = fd.latest("fcf")
        if fcf is not None:
            highlights.append(f"Free cash flow of **${fcf / 1000:.1f}M**")

        de = fd.de_ratio()
        if de is not None:
            highlights.append(f"Debt-to-Equity ratio of **{de.iloc[-1]:.2f}x**")

        for h in highlights:
            st.markdown(f"- {h}")

    # ── Profitability Tab ──
    with tab_profit:
        st.markdown('<div class="section-header">Margin Analysis</div>', unsafe_allow_html=True)

        fig = chart_margin_trends(fd)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

        st.markdown('<div class="section-header">Return Metrics</div>', unsafe_allow_html=True)

        fig = chart_returns(fd)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

        st.markdown('<div class="section-header">Revenue to Net Income Bridge</div>',
                    unsafe_allow_html=True)

        fig = chart_waterfall(fd)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

        # Profitability table
        st.markdown('<div class="section-header">Profitability Ratios Summary</div>',
                    unsafe_allow_html=True)
        ratio_table = []
        for name, fn in [("Gross Margin", fd.gross_margin), ("EBITDA Margin", fd.ebitda_margin),
                         ("Net Margin", fd.net_margin), ("ROE", fd.roe), ("ROA", fd.roa),
                         ("ROIC", fd.roic)]:
            val = fn()
            if val is not None:
                row = {"Metric": name}
                for y, v in zip(fd.years, val.values):
                    row[str(y)] = f"{v:.1%}" if not np.isnan(v) else "N/A"
                ratio_table.append(row)
        if ratio_table:
            render_table(pd.DataFrame(ratio_table))

    # ── Liquidity & Leverage Tab ──
    with tab_liquidity:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="section-header">Liquidity Ratios</div>', unsafe_allow_html=True)
            fig = chart_liquidity(fd)
            if fig:
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown('<div class="section-header">Leverage Metrics</div>', unsafe_allow_html=True)
            fig = chart_leverage(fd)
            if fig:
                st.plotly_chart(fig, use_container_width=True)

        st.markdown('<div class="section-header">Working Capital Analysis</div>',
                    unsafe_allow_html=True)
        fig = chart_working_capital(fd)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

        # Summary table
        st.markdown('<div class="section-header">Liquidity & Leverage Summary</div>',
                    unsafe_allow_html=True)
        ratio_table = []
        for name, fn, formatter in [
            ("Current Ratio", fd.current_ratio, lambda v: f"{v:.2f}x"),
            ("Quick Ratio", fd.quick_ratio, lambda v: f"{v:.2f}x"),
            ("D/E Ratio", fd.de_ratio, lambda v: f"{v:.2f}x"),
            ("Debt/EBITDA", fd.debt_to_ebitda, lambda v: f"{v:.1f}x"),
            ("Interest Coverage", fd.interest_coverage, lambda v: f"{v:.1f}x"),
            ("DSO", fd.dso, lambda v: f"{v:.0f} days"),
            ("DPO", fd.dpo, lambda v: f"{v:.0f} days"),
            ("DIO", fd.dio, lambda v: f"{v:.0f} days"),
            ("Cash Conversion Cycle", fd.ccc, lambda v: f"{v:.0f} days"),
        ]:
            val = fn()
            if val is not None:
                row = {"Metric": name}
                for y, v in zip(fd.years, val.values):
                    row[str(y)] = formatter(v) if not np.isnan(v) else "N/A"
                ratio_table.append(row)
        if ratio_table:
            render_table(pd.DataFrame(ratio_table))

    # ── Health Score Tab ──
    with tab_health:
        col1, col2 = st.columns([1, 1])

        with col1:
            st.markdown('<div class="section-header">Overall Health Score</div>',
                        unsafe_allow_html=True)
            fig = chart_gauge(health["overall"])
            st.plotly_chart(fig, use_container_width=True)

            score = health["overall"]
            if score >= 4.0:
                badge_class, badge_label = "health-excellent", "Excellent"
            elif score >= 3.0:
                badge_class, badge_label = "health-good", "Good"
            elif score >= 2.5:
                badge_class, badge_label = "health-fair", "Fair"
            elif score >= 1.5:
                badge_class, badge_label = "health-weak", "Weak"
            else:
                badge_class, badge_label = "health-critical", "Critical"
            st.markdown(
                f'<div style="text-align:center;margin-top:-10px;">'
                f'<span class="health-badge {badge_class}">{badge_label}</span></div>',
                unsafe_allow_html=True,
            )

            # Category breakdown
            st.markdown("")
            st.markdown('<div class="section-header">Category Breakdown</div>',
                        unsafe_allow_html=True)
            for cat, score_val in health["categories"].items():
                bar_pct = score_val / 5 * 100
                if score_val >= 4:
                    bar_color = COLORS["green"]
                elif score_val >= 3:
                    bar_color = "#65a30d"
                elif score_val >= 2:
                    bar_color = "#ca8a04"
                else:
                    bar_color = COLORS["red"]
                st.markdown(
                    f'<div style="margin-bottom:8px;">'
                    f'<div style="display:flex;justify-content:space-between;margin-bottom:2px;">'
                    f'<span style="font-weight:600;color:{th["text"]};">{cat}</span>'
                    f'<span style="font-weight:700;color:{bar_color};">{score_val:.1f}/5.0</span>'
                    f'</div>'
                    f'<div style="background:{th["card_border"]};border-radius:4px;height:10px;">'
                    f'<div style="background:{bar_color};border-radius:4px;height:10px;'
                    f'width:{bar_pct}%;"></div></div></div>',
                    unsafe_allow_html=True,
                )

        with col2:
            st.markdown('<div class="section-header">Health Radar</div>', unsafe_allow_html=True)
            fig = chart_radar(health)
            st.plotly_chart(fig, use_container_width=True)

            # Critical flags
            st.markdown('<div class="section-header">Critical Flags</div>', unsafe_allow_html=True)
            flags = get_critical_flags(fd)
            for f in flags:
                css = "flag-card"
                if f["level"] == "warning":
                    css += " warning"
                elif f["level"] == "ok":
                    css += " ok"
                icon = {"critical": "&#9888;", "warning": "&#9888;", "ok": "&#10003;"}[f["level"]]
                st.markdown(f'<div class="{css}">{icon} {f["msg"]}</div>', unsafe_allow_html=True)

            # Data completeness
            st.markdown("")
            completeness = fd.data_completeness()
            comp_color = COLORS["green"] if completeness >= 0.8 else (
                "#ca8a04" if completeness >= 0.5 else COLORS["red"])
            st.markdown(
                f'<div class="section-header">Data Completeness</div>'
                f'<div style="text-align:center;padding:16px;">'
                f'<span style="font-size:2rem;font-weight:700;color:{comp_color};">'
                f'{completeness:.0%}</span>'
                f'<br><span style="color:{th["text_muted"]};font-size:0.85rem;">'
                f'of key financial line items detected</span></div>',
                unsafe_allow_html=True,
            )

        # Methodology
        with st.expander("Scoring Methodology"):
            st.markdown("""
**Each category is scored 1-5 based on the latest year's metrics:**

| Category | Metrics Used | 5 (Excellent) | 3 (Average) | 1 (Poor) |
|---|---|---|---|---|
| **Profitability** | Gross Margin, Net Margin, ROE | GM>40%, NM>15%, ROE>20% | GM>20%, NM>3%, ROE>6% | GM<10%, NM<0%, ROE<0% |
| **Liquidity** | Current Ratio, Quick Ratio | CR>2.0, QR>1.5 | CR>1.2, QR>0.7 | CR<1.0, QR<0.5 |
| **Leverage** | D/E, Debt/EBITDA, Int. Coverage | D/E<0.3, D/EB<1.0, IC>8 | D/E<1.5, D/EB<3.5, IC>2 | D/E>3.0, D/EB>5.0, IC<1 |
| **Efficiency** | CCC, ROA | CCC<30d, ROA>10% | CCC<90d, ROA>3% | CCC>120d, ROA<0% |
| **Growth** | Revenue CAGR | >20% | >5% | <0% |

**Overall Score** = Weighted average (Profitability 25%, Liquidity 20%, Leverage 20%, Growth 20%, Efficiency 15%)

**Critical Flags** trigger on: Negative equity, 3-year margin decline, Debt/EBITDA >4x, Current ratio <1x, Net losses, Interest coverage <2x.
""")


if __name__ == "__main__":
    main()
