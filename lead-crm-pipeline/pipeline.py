"""
Automation engine — processes incoming leads and schedules follow-ups.

In production this would:
- Actually send WhatsApp messages via Twilio
- Actually send emails via SMTP
- Actually push rows to Google Sheets

For this portfolio demo, it simulates all channels and logs everything.
"""

from datetime import datetime, timedelta
from config import FOLLOW_UP_SCHEDULE, TEMPLATES, DEMO_COMPANY
import database as db


def process_new_lead(lead_id):
    """Full automation pipeline for a new lead."""
    lead = db.get_lead(lead_id)
    if not lead:
        return []

    scheduled = []

    # Schedule all follow-ups from the template
    for step in FOLLOW_UP_SCHEDULE:
        template = TEMPLATES.get(step["template"])
        if not template:
            continue

        # Calculate scheduled time
        send_at = datetime.fromisoformat(lead["created_at"]) + timedelta(days=step["day"])

        # Render template with lead data
        context = {
            "name": lead["name"].split()[0],  # First name only
            **DEMO_COMPANY,
        }
        body = template["body"].format(**context)
        subject = template["subject"].format(**context) if template["subject"] else None

        event_id = db.schedule_event(
            lead_id=lead_id,
            event_type="follow_up",
            channel=step["type"],
            subject=subject,
            body=body,
            scheduled_at=send_at.isoformat(),
        )
        scheduled.append({
            "event_id": event_id,
            "day": step["day"],
            "channel": step["type"],
            "template": step["template"],
        })

    # Log the automation
    db.log_activity(
        lead_id,
        "automation_started",
        f"Scheduled {len(scheduled)} follow-ups over {FOLLOW_UP_SCHEDULE[-1]['day']} days",
    )

    return scheduled


def execute_pending_events():
    """Process all events that are due. Returns list of executed events."""
    pending = db.get_pending_events()
    executed = []

    for event in pending:
        # Simulate sending
        success = _simulate_send(event)

        if success:
            db.mark_event_executed(event["id"])
            db.log_activity(
                event["lead_id"],
                f"{event['channel']}_sent",
                f"Sent {event['channel']}: {event.get('subject') or 'message'} to {event['lead_name']}",
            )
            executed.append(event)

    return executed


def _simulate_send(event):
    """
    Simulate sending a message. In production, this would call:
    - Twilio API for WhatsApp
    - SMTP for email
    - Google Sheets API for spreadsheet logging

    For the demo, it always succeeds.
    """
    channel = event["channel"]

    if channel == "whatsapp":
        # In production: twilio_client.messages.create(...)
        print(f"[SIM] WhatsApp → {event.get('lead_phone', 'N/A')}: {event['body'][:50]}...")
        return True

    elif channel == "email":
        # In production: smtplib.SMTP(...) or SendGrid API
        print(f"[SIM] Email → {event.get('lead_email', 'N/A')}: {event['subject']}")
        return True

    return False


def get_pipeline_summary():
    """Get a visual summary of the pipeline for the dashboard."""
    stages = db.get_leads_by_stage()
    total_value = sum(d["total_value"] for d in stages.values())
    total_leads = sum(d["count"] for d in stages.values())
    return {
        "stages": stages,
        "total_value": total_value,
        "total_leads": total_leads,
    }
