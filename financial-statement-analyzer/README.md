# Financial Statement Analyzer

A Streamlit web app that auto-detects and analyzes financial statements from Excel files. Upload a workbook with P&L, Balance Sheet, and Cash Flow tabs — the engine identifies line items, calculates 20+ financial ratios, scores company health, and generates interactive visualizations.

Built as the web counterpart to a compiled macOS screening app used in production at a boutique PE/consulting firm.

## Features

- **Auto-Detection Engine** — Fuzzy-matches sheet names and line items across English and Spanish naming conventions
- **20+ Financial Ratios** — Profitability, liquidity, leverage, efficiency, and growth metrics
- **Health Scoring** — 1-5 scoring per category with an overall company health gauge and critical issue flags
- **Interactive Charts** — Trend lines, radar charts, and revenue-to-net-income waterfall (Plotly)
- **Built-in Sample** — 5-year financials for "Global Materials Corp" (synthetic manufacturing company)
- **Export** — Download full analysis as an Excel workbook

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Input Format

The app accepts `.xlsx` files with tabs for:
- **Income Statement** (P&L, Estado de Resultados, etc.)
- **Balance Sheet** (BS, Balance General, etc.)
- **Cash Flow Statement** (CF, Flujo de Efectivo, etc.)

Line items are matched via keyword detection — no rigid template required.

## Tech Stack

- Python 3.10+
- Streamlit
- Pandas / NumPy
- Plotly
- RapidFuzz (fuzzy matching)
- XlsxWriter (export)

## Author

Juan Mendez — Financial Analyst & Python Developer
