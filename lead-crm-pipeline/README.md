# LeadFlow — Lead Capture & CRM Automation Pipeline

Automated lead capture and follow-up system. When a lead comes in (from a website form, Typeform, Zapier, or any webhook), LeadFlow automatically schedules WhatsApp messages and emails over 14 days.

**Built for:** Small businesses, agencies, and freelancers who want automated lead nurturing without paying for HubSpot or Salesforce.

## Features

### Lead Capture Webhook
- Universal endpoint accepts JSON or form data from any source
- Triggers automated follow-up sequence immediately
- Returns lead ID and automation count

### Automation Engine
- 5-step follow-up sequence (Day 0, 1, 3, 7, 14)
- WhatsApp + Email channels, alternating
- Customizable message templates with merge fields
- Simulated delivery (production-ready architecture)

### CRM Dashboard
- Pipeline funnel visualization
- KPIs: pipeline value, conversion rate, new leads
- Source breakdown with bar chart
- Recent activity feed
- Upcoming follow-ups queue

### Pipeline View
- Kanban board with all 7 stages
- Click-through to lead details

### Lead Management
- Filter by stage, source, or search
- Full lead detail with contact info, notes, timeline
- Stage updates with one click
- Note-taking with timestamps
- Complete automation timeline per lead

## Tech Stack
- **Backend:** FastAPI + SQLite
- **Frontend:** Jinja2 templates + vanilla CSS/JS
- **Design:** Teal/emerald accent, light sidebar, DM Sans font
- **Architecture:** Webhook → Pipeline Engine → Scheduled Events → Execution

## Quick Start

```bash
pip install -r requirements.txt
python seed_data.py          # Populate 20 demo leads
python app.py                # Start server at http://localhost:8001
```

- **Dashboard:** http://localhost:8001/
- **Pipeline:** http://localhost:8001/pipeline
- **Leads:** http://localhost:8001/leads
- **Capture Form:** http://localhost:8001/capture
- **Webhook:** POST http://localhost:8001/webhook/lead

## Project Structure
```
├── app.py              # FastAPI routes
├── pipeline.py         # Automation engine
├── config.py           # Stages, templates, settings
├── database.py         # SQLite models
├── seed_data.py        # Demo data generator
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── pipeline.html
│   ├── leads.html
│   ├── lead_detail.html
│   └── capture.html
├── static/
│   ├── style.css
│   └── script.js
└── requirements.txt
```

## Author
Juan Mendez — Dealflow Analyst & Automation Developer
