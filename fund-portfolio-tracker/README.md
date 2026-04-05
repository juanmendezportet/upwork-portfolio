# Fund Portfolio Tracker

Interactive Streamlit dashboard for venture capital and private equity fund performance tracking. Upload your fund data or explore the built-in sample fund to visualize portfolio construction, returns, and scenario analysis.

## Features

- **Fund Dashboard** — Total committed, called, and distributed capital with TVPI, DPI, RVPI, and IRR (XIRR methodology)
- **Portfolio Company View** — Individual company cards with MOIC, status indicators, and sector/stage breakdown
- **Performance Analytics** — J-curve visualization, capital deployment over time, return distribution, PME benchmark comparison, vintage year analysis
- **Scenario Modeling** — Adjust exit multiples for unrealized investments and see real-time impact on fund returns
- **Export** — Download a formatted Excel workbook with fund summary, portfolio detail, and cashflow data

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data Format

Upload an Excel or CSV file with two sheets (or two files):

### Investments Sheet
| Column | Description |
|--------|-------------|
| company | Company name |
| sector | Industry sector |
| stage | Investment stage (Pre-Seed, Seed, Series A, etc.) |
| status | Active, Exited, or Written Off |
| investment_date | Date of initial investment |
| invested_amount | Capital invested (USD) |
| current_nav | Current fair value / exit proceeds |
| exit_date | Date of exit (if applicable) |

### Cashflows Sheet
| Column | Description |
|--------|-------------|
| date | Cashflow date |
| amount | Negative = capital call, Positive = distribution |
| type | call or distribution |
| description | Optional note |

## Built-in Sample

**Apex Ventures Fund I** — A synthetic $5M seed-stage fund with 8 portfolio companies across 3 vintage years (2021-2023), demonstrating realistic VC return patterns including winners, losses, and the J-curve effect.

## Tech Stack

- Streamlit, Plotly, Pandas, SciPy (XIRR), OpenPyXL/XlsxWriter

## Author

Built by Juan Mendez — fund manager, financial modeler, and Python developer.
