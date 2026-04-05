"""
Seed the database with realistic demo leads across all pipeline stages.
"""

import random
from datetime import datetime, timedelta
import database as db
import pipeline

LEADS = [
    {"name": "María García", "email": "maria@techstart.io", "phone": "+18095551001", "company": "TechStart", "source": "website", "value": 5000},
    {"name": "Carlos Reyes", "email": "carlos@reyes.com", "phone": "+18095551002", "company": "Reyes & Asociados", "source": "referral", "value": 3500},
    {"name": "Ana Martínez", "email": "ana@cloudnine.co", "phone": "+18095551003", "company": "CloudNine", "source": "social", "value": 8000},
    {"name": "José Hernández", "email": "jose@hernandezcorp.com", "phone": "+18095551004", "company": "Hernández Corp", "source": "website", "value": 12000},
    {"name": "Laura Pérez", "email": "laura@greenfield.do", "phone": "+18095551005", "company": "GreenField DR", "source": "event", "value": 6500},
    {"name": "Miguel Santos", "email": "miguel@santos.io", "phone": "+18095551006", "company": "Santos Digital", "source": "cold", "value": 4000},
    {"name": "Sofía López", "email": "sofia@legaltech.com", "phone": "+18095551007", "company": "LegalTech RD", "source": "referral", "value": 15000},
    {"name": "Pedro Cruz", "email": "pedro@cruzlogistics.com", "phone": "+18095551008", "company": "Cruz Logistics", "source": "website", "value": 7500},
    {"name": "Gabriela Morales", "email": "gabi@moralesdesign.co", "phone": "+18095551009", "company": "Morales Design", "source": "social", "value": 2500},
    {"name": "Rafael Díaz", "email": "rafa@diazauto.com", "phone": "+18095551010", "company": "Díaz Auto", "source": "event", "value": 9000},
    {"name": "Isabella Torres", "email": "isa@torresconsulting.com", "phone": "+18095551011", "company": "Torres Consulting", "source": "referral", "value": 11000},
    {"name": "Francisco Ramírez", "email": "frank@rapidtech.do", "phone": "+18095551012", "company": "RapidTech", "source": "website", "value": 3000},
    {"name": "Valentina Castillo", "email": "val@castillofoods.com", "phone": "+18095551013", "company": "Castillo Foods", "source": "cold", "value": 5500},
    {"name": "Antonio Medina", "email": "antonio@medinagroup.com", "phone": "+18095551014", "company": "Medina Group", "source": "website", "value": 20000},
    {"name": "Carmen Vásquez", "email": "carmen@vasquezmedia.com", "phone": "+18095551015", "company": "Vásquez Media", "source": "social", "value": 4500},
    {"name": "Luis Jiménez", "email": "luis@jimenezfarm.com", "phone": "+18095551016", "company": "Jiménez Farms", "source": "event", "value": 7000},
    {"name": "Rosa Gómez", "email": "rosa@gomezhealth.do", "phone": "+18095551017", "company": "Gómez Health", "source": "website", "value": 6000},
    {"name": "Daniel Rodríguez", "email": "daniel@rodriguezdev.com", "phone": "+18095551018", "company": "Rodríguez Dev", "source": "referral", "value": 8500},
    {"name": "Patricia Luna", "email": "patricia@lunastyle.com", "phone": "+18095551019", "company": "Luna Style", "source": "social", "value": 3200},
    {"name": "Marcos Feliz", "email": "marcos@feliztech.do", "phone": "+18095551020", "company": "Feliz Tech", "source": "cold", "value": 10000},
]

# Assign stages with a realistic distribution
STAGE_DISTRIBUTION = [
    ("new", 4),
    ("contacted", 4),
    ("qualified", 3),
    ("proposal", 3),
    ("negotiation", 2),
    ("won", 3),
    ("lost", 1),
]


def seed():
    db.init_db()

    # Check if already seeded
    existing = db.get_leads(limit=1)
    if existing:
        print("Database already has data. Delete leadflow.db to re-seed.")
        return

    # Build stage assignment list
    stage_list = []
    for stage, count in STAGE_DISTRIBUTION:
        stage_list.extend([stage] * count)
    random.shuffle(stage_list)

    now = datetime.now()

    for i, lead_data in enumerate(LEADS):
        # Spread creation dates over the last 30 days
        days_ago = random.randint(1, 30)
        created = now - timedelta(days=days_ago, hours=random.randint(0, 12))

        lead_id = db.create_lead(**lead_data)

        # Set creation timestamp
        with db.get_db() as conn:
            conn.execute(
                "UPDATE leads SET created_at = ?, updated_at = ? WHERE id = ?",
                (created.isoformat(), created.isoformat(), lead_id),
            )

        # Schedule follow-ups
        pipeline.process_new_lead(lead_id)

        # Fix event timestamps relative to lead creation
        with db.get_db() as conn:
            events = conn.execute(
                "SELECT id, scheduled_at FROM events WHERE lead_id = ?", (lead_id,)
            ).fetchall()
            for event in events:
                # Recalculate based on actual creation date
                original = datetime.fromisoformat(event["scheduled_at"])
                # Events in the past should be marked as sent
                if original < now:
                    conn.execute(
                        "UPDATE events SET status = 'sent', executed_at = ? WHERE id = ?",
                        (original.isoformat(), event["id"]),
                    )

        # Advance stage
        stage = stage_list[i % len(stage_list)]
        if stage != "new":
            db.update_lead_stage(lead_id, stage)

        # Add notes for some leads
        if random.random() < 0.5:
            notes = random.choice([
                "Interested in WhatsApp bot for their restaurant chain",
                "Needs CRM integration with HubSpot — follow up next week",
                "Budget approved, waiting on internal sign-off",
                "Referred by Carlos — warm lead, schedule demo ASAP",
                "Met at startup event — interested in data pipeline automation",
                "Price-sensitive — offer starter package first",
                "Decision maker is the COO, not the contact",
                "Has existing system they want to migrate from",
            ])
            timestamp = created.strftime("%Y-%m-%d %H:%M")
            db.update_lead(lead_id, notes=f"[{timestamp}] {notes}")

    stats = db.get_dashboard_stats()
    print(f"✅ Seeded {stats['total_leads']} leads across pipeline")
    print(f"   Pipeline value: ${stats['pipeline_value']:,.0f}")
    print(f"   Won: {stats['won_count']} deals (${stats['won_value']:,.0f})")
    print(f"   Conversion rate: {stats['conversion_rate']:.1f}%")


if __name__ == "__main__":
    seed()
