"""
LeadFlow — Lead Capture & CRM Automation Pipeline Configuration
"""

APP = {
    "name": "LeadFlow",
    "tagline": "Capture → Qualify → Convert",
    "version": "1.0",
}

# Pipeline stages (in order)
PIPELINE_STAGES = [
    {"key": "new", "label": "New Lead", "color": "#6366f1", "icon": "🆕"},
    {"key": "contacted", "label": "Contacted", "color": "#3b82f6", "icon": "📧"},
    {"key": "qualified", "label": "Qualified", "color": "#f59e0b", "icon": "⭐"},
    {"key": "proposal", "label": "Proposal Sent", "color": "#8b5cf6", "icon": "📄"},
    {"key": "negotiation", "label": "Negotiation", "color": "#f97316", "icon": "🤝"},
    {"key": "won", "label": "Won", "color": "#22c55e", "icon": "🎉"},
    {"key": "lost", "label": "Lost", "color": "#ef4444", "icon": "❌"},
]

STAGE_LOOKUP = {s["key"]: s for s in PIPELINE_STAGES}

# Lead sources
LEAD_SOURCES = [
    {"key": "website", "label": "Website Form", "icon": "🌐"},
    {"key": "whatsapp", "label": "WhatsApp", "icon": "💬"},
    {"key": "referral", "label": "Referral", "icon": "🤝"},
    {"key": "social", "label": "Social Media", "icon": "📱"},
    {"key": "cold", "label": "Cold Outreach", "icon": "📞"},
    {"key": "event", "label": "Event/Fair", "icon": "🎪"},
    {"key": "other", "label": "Other", "icon": "📌"},
]

SOURCE_LOOKUP = {s["key"]: s for s in LEAD_SOURCES}

# Automated follow-up schedule (days after lead creation)
FOLLOW_UP_SCHEDULE = [
    {"day": 0, "type": "whatsapp", "template": "welcome"},
    {"day": 1, "type": "email", "template": "intro"},
    {"day": 3, "type": "email", "template": "value_prop"},
    {"day": 7, "type": "whatsapp", "template": "check_in"},
    {"day": 14, "type": "email", "template": "case_study"},
]

# Message templates
TEMPLATES = {
    "welcome": {
        "channel": "whatsapp",
        "subject": None,
        "body": (
            "Hi {name}! 👋 Thanks for your interest in {company_name}.\n\n"
            "I'm {rep_name}, and I'll be helping you out. "
            "Is there anything specific you'd like to know?\n\n"
            "Feel free to reply anytime — I'm here to help!"
        ),
    },
    "intro": {
        "channel": "email",
        "subject": "Welcome to {company_name} — Here's what we can do for you",
        "body": (
            "Hi {name},\n\n"
            "Thanks for reaching out! I wanted to personally introduce myself. "
            "I'm {rep_name} from {company_name}.\n\n"
            "Based on what you shared, I think we can help with:\n"
            "• {service_1}\n"
            "• {service_2}\n"
            "• {service_3}\n\n"
            "Would you have 15 minutes this week for a quick call? "
            "I'd love to learn more about your needs.\n\n"
            "Best,\n{rep_name}"
        ),
    },
    "value_prop": {
        "channel": "email",
        "subject": "How {company_name} helped businesses like yours",
        "body": (
            "Hi {name},\n\n"
            "I wanted to share a quick success story. One of our clients "
            "was facing similar challenges and saw {result} within {timeframe}.\n\n"
            "I'd love to explore if we can achieve similar results for you.\n\n"
            "Are you available for a brief call?\n\n"
            "Best,\n{rep_name}"
        ),
    },
    "check_in": {
        "channel": "whatsapp",
        "subject": None,
        "body": (
            "Hey {name}! Just checking in 😊\n\n"
            "Did you have a chance to look at our email? "
            "Happy to answer any questions you might have.\n\n"
            "No pressure at all — just want to make sure you have everything you need!"
        ),
    },
    "case_study": {
        "channel": "email",
        "subject": "{name}, here's how we deliver results",
        "body": (
            "Hi {name},\n\n"
            "I know you're busy, so I'll keep this short.\n\n"
            "Here are 3 things our clients love most:\n"
            "1. Fast turnaround — most projects delivered in under 2 weeks\n"
            "2. Transparent pricing — no hidden fees or surprises\n"
            "3. Ongoing support — we don't disappear after delivery\n\n"
            "If any of that resonates, I'd love to chat.\n\n"
            "Best,\n{rep_name}"
        ),
    },
}

# Demo company settings
DEMO_COMPANY = {
    "company_name": "TechPulse Solutions",
    "rep_name": "Juan Mendez",
    "service_1": "Custom automation workflows",
    "service_2": "CRM integration & data pipelines",
    "service_3": "WhatsApp business bots",
    "result": "40% reduction in manual follow-up time",
    "timeframe": "3 weeks",
}
