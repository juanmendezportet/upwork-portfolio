# Daily Tracker — Personal Productivity System

A daily accountability dashboard that tracks goals, habits, nutrition, and project progress across multiple workstreams. Inspired by a real daily-driver system I built and use every day to manage financial planning, academic commitments, and health targets simultaneously.

## Features

- **Hero Dashboard** — At-a-glance stat pills with progress bars across 3 life goals (Financial, Academic, Health)
- **Question of the Day** — Dual-tab system: one CFA-style finance/investing question + one philosophy/reflection question, with answer reveal and explanations
- **Hit List** — Daily non-negotiable tasks with overdue badges, deadline tracking, and goal-aligned tagging
- **Action Board** — Tab-based weekly project tracker across 4 workstreams with carry-over badges and per-project progress
- **Progress Trackers** — 2x2 grid with GitHub-style activity dots (30 days), weekly pip bars, and monthly briefing lines per project
- **Nutrition Logging** — Meal slot system with suggested meals, food search overlay, macro tracking (cal/protein/carbs/fat/fiber), and calorie bar
- **Dual Heatmaps** — Fitness heatmap (run/gym/both/rest) + nutrition heatmap (on-plan/logged/none), GitHub contribution graph style
- **Calendar View** — Today's events + next 14 days upcoming
- **Email Inbox Triage** — Collapsible inbox with Action Required vs. FYI categorization, showing email integration capability

## Quick Start

```bash
python3 app.py
# Open http://localhost:8507
```

No dependencies required — pure HTML/CSS/JS served by a simple Python HTTP server.

## Technical Stack

- **Vanilla HTML/CSS/JS** — Zero dependencies, single-file app
- **CSS Custom Properties** — Full design system with warm off-white palette, gold accents, and goal-specific color coding
- **localStorage** — Checkbox state, logged meals, and food selections persist across reloads
- **Responsive** — Mobile-friendly layout with breakpoints at 600px

## Architecture

Single HTML file with embedded data, render engine, and interactive handlers. Demo data is realistic but synthetic — designed to show all features working together without requiring a backend.

Key patterns:
- Card-based layout with consistent header/body structure
- Tab switching for QOTD (CFA/Reflect) and Action Board (4 projects)
- Food search overlay (bottom sheet) with fuzzy matching against a 20-item food database
- Dual GitHub-style heatmaps generated from 8 weeks of synthetic data
- State persistence keyed by date — each day gets its own checkpoint

## Screenshots

Run the app locally to see the full dashboard.

## About

A portfolio piece demonstrating full-stack productivity tool development. Based on a real accountability system used daily for goal tracking, nutrition logging, fitness monitoring, and multi-project task management.
