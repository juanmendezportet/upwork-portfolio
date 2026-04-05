# Accountability Dashboard

A personal/team accountability dashboard built with Streamlit that tracks goals, habits, and daily performance. Inspired by a real daily-driver productivity system I built and use every day.

## Features

- **Goal Tracking** — Define goals with targets, deadlines, milestones, and visual progress bars across Financial, Health, Career, and Education categories
- **Daily Task Management** — Priority-based task lists with completion streaks and daily rates
- **Habit Tracker** — Calendar heatmap (GitHub-style), streak tracking, weekly/monthly consistency rates
- **Performance Dashboard** — KPI cards, weekly trends, goal progress over time, category breakdowns
- **Weekly Report Export** — Generate downloadable summary reports

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Technical Stack

- **Streamlit** — UI framework with custom CSS theming
- **Plotly** — Interactive charts (heatmaps, area charts, bar charts, donuts)
- **Pandas/NumPy** — Data generation and manipulation
- **Session State** — All data managed in-memory (no external DB needed)

## Architecture

Single-file Streamlit app with modular sections. 90 days of synthetic data generated on first load to demonstrate all features realistically — weekday completion rates higher than weekends, natural variance in streaks, goals at different progress stages.

## Screenshots

Run the app locally to see the full dashboard.

## About

Built by Juan Mendez as a portfolio piece demonstrating full-stack productivity tool development. Based on a real accountability system used daily for goal tracking, fitness logging, and task management.
