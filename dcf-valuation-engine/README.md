# DCF Valuation Engine

A professional-grade Discounted Cash Flow valuation tool built with Streamlit. Upload financial statements or use sample data to generate a complete DCF model with projected financials, WACC build-up, terminal value analysis, sensitivity tables, and a football field valuation chart.

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red)
![License](https://img.shields.io/badge/License-MIT-green)

## Features

- **Flexible Data Input** — Upload Excel/CSV financial statements or use built-in sample data (TechFlow Solutions, a growing SaaS company)
- **Auto-Detection** — Automatically maps uploaded line items to standard financial categories (revenue, EBITDA, capex, working capital, etc.)
- **5-Year DCF Projection** — Revenue growth, margin assumptions, and reinvestment rates — all editable via sidebar sliders
- **WACC Build-Up** — Full build-up method: risk-free rate, equity risk premium, size premium, country risk premium, company-specific risk, cost of debt, and capital structure
- **Dual Terminal Value** — Gordon Growth Model and Exit Multiple methods, with adjustable weighting
- **EV-to-Equity Bridge** — Enterprise Value to Equity Value waterfall with net debt, minority interest, and other adjustments
- **Sensitivity Analysis** — WACC vs. terminal growth rate matrix with color-coded heatmap
- **Football Field Chart** — Visual range of implied valuations across methodologies
- **Excel Export** — Download the complete model as a multi-tab Excel workbook

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## How It Works

1. **Load Data** — Choose sample data or upload your own P&L and Balance Sheet
2. **Set Assumptions** — Adjust growth rates, margins, WACC components, and terminal value parameters in the sidebar
3. **Review Output** — Examine projected financials, FCF build-up, valuation summary, sensitivity table, and football field
4. **Export** — Download the full model as an Excel workbook

## Sample Company: TechFlow Solutions

The built-in sample is a B2B SaaS company with 3 years of historical financials:
- Revenue: $12M to $22M (rapid growth phase)
- EBITDA margins expanding from 18% to 25%
- Asset-light model with modest capex
- Realistic working capital dynamics

## Technical Stack

| Component | Technology |
|-----------|------------|
| Frontend | Streamlit |
| Charts | Plotly |
| Data | Pandas, NumPy |
| Export | XlsxWriter, OpenPyXL |

## Author

**Juan Mendez** — Financial Analyst at AOV Capital, building valuation models and deal analysis tools for PE/consulting engagements.

- [Upwork Profile](https://www.upwork.com/)
- [LinkedIn](https://www.linkedin.com/)
