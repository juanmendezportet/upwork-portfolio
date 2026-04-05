# La Dulce Vida — WhatsApp Order Bot

WhatsApp Business ordering bot for a bakery, with a real-time admin dashboard.

**Built for:** Restaurants, bakeries, and small businesses that want to take orders via WhatsApp.

## Features

### WhatsApp Bot
- Conversational ordering flow (browse menu → add items → confirm)
- Fuzzy item name matching (handles typos and shortcuts)
- Cart management with real-time totals
- Order confirmation with tracking number
- ITBIS tax calculation + delivery fee logic

### Admin Dashboard
- Real-time KPIs: orders, revenue, avg order value
- Order management with status updates (pending → preparing → ready → delivered)
- Customer profiles with lifetime spend
- Top items and hourly order charts
- Status filtering and order detail views

### Chat Simulator
- WhatsApp-style interface for testing the bot without Twilio
- Quick-reply buttons for common actions
- Works entirely in-browser

## Tech Stack
- **Backend:** FastAPI + SQLite
- **Frontend:** Jinja2 templates + vanilla CSS/JS
- **Bot:** Custom state machine with fuzzy matching
- **WhatsApp API:** Twilio (swappable to Meta Cloud API)

## Quick Start

```bash
pip install -r requirements.txt
python seed_data.py          # Populate demo data
python app.py                # Start server at http://localhost:8000
```

- **Chat simulator:** http://localhost:8000/chat
- **Admin dashboard:** http://localhost:8000/admin
- **Twilio webhook:** POST http://localhost:8000/webhook

## Project Structure
```
├── app.py              # FastAPI routes (webhook + admin + chat)
├── bot.py              # Conversation state machine
├── config.py           # Menu, branding, messages
├── database.py         # SQLite models and queries
├── seed_data.py        # Demo data generator
├── templates/          # Jinja2 HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── orders.html
│   ├── order_detail.html
│   └── chat.html
├── static/
│   ├── style.css
│   └── script.js
└── requirements.txt
```

## Author
Juan Mendez — Dealflow Analyst & Python Developer
