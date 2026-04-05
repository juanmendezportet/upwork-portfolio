"""
Database layer — SQLite models for leads, events, and follow-ups.
"""

import sqlite3
import os
from datetime import datetime, timedelta
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), "leadflow.db")


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                company TEXT,
                source TEXT NOT NULL DEFAULT 'website',
                stage TEXT NOT NULL DEFAULT 'new',
                value REAL DEFAULT 0,
                notes TEXT,
                tags TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                converted_at TEXT,
                lost_at TEXT,
                lost_reason TEXT
            );

            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER NOT NULL,
                type TEXT NOT NULL,
                channel TEXT,
                subject TEXT,
                body TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                scheduled_at TEXT NOT NULL,
                executed_at TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (lead_id) REFERENCES leads(id)
            );

            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (lead_id) REFERENCES leads(id)
            );

            CREATE INDEX IF NOT EXISTS idx_leads_stage ON leads(stage);
            CREATE INDEX IF NOT EXISTS idx_leads_source ON leads(source);
            CREATE INDEX IF NOT EXISTS idx_events_status ON events(status);
            CREATE INDEX IF NOT EXISTS idx_events_scheduled ON events(scheduled_at);
        """)


# --- Lead CRUD ---

def create_lead(name, email=None, phone=None, company=None, source="website", value=0, notes=None):
    now = datetime.now().isoformat()
    with get_db() as db:
        cursor = db.execute(
            """INSERT INTO leads (name, email, phone, company, source, value, notes, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, email, phone, company, source, value, notes, now, now),
        )
        lead_id = cursor.lastrowid
        db.execute(
            "INSERT INTO activity_log (lead_id, action, details, timestamp) VALUES (?, ?, ?, ?)",
            (lead_id, "lead_created", f"New lead from {source}: {name}", now),
        )
        return lead_id


def get_lead(lead_id):
    with get_db() as db:
        row = db.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
        return dict(row) if row else None


def update_lead(lead_id, **kwargs):
    now = datetime.now().isoformat()
    kwargs["updated_at"] = now
    sets = ", ".join(f"{k} = ?" for k in kwargs)
    vals = list(kwargs.values()) + [lead_id]
    with get_db() as db:
        db.execute(f"UPDATE leads SET {sets} WHERE id = ?", vals)


def update_lead_stage(lead_id, new_stage):
    now = datetime.now().isoformat()
    with get_db() as db:
        old = db.execute("SELECT stage FROM leads WHERE id = ?", (lead_id,)).fetchone()
        old_stage = old["stage"] if old else "unknown"
        extra = {}
        if new_stage == "won":
            extra["converted_at"] = now
        elif new_stage == "lost":
            extra["lost_at"] = now
        sets = "stage = ?, updated_at = ?"
        vals = [new_stage, now]
        for k, v in extra.items():
            sets += f", {k} = ?"
            vals.append(v)
        vals.append(lead_id)
        db.execute(f"UPDATE leads SET {sets} WHERE id = ?", vals)
        db.execute(
            "INSERT INTO activity_log (lead_id, action, details, timestamp) VALUES (?, ?, ?, ?)",
            (lead_id, "stage_changed", f"{old_stage} → {new_stage}", now),
        )


def get_leads(stage=None, source=None, search=None, limit=100, offset=0):
    with get_db() as db:
        query = "SELECT * FROM leads WHERE 1=1"
        params = []
        if stage and stage != "all":
            query += " AND stage = ?"
            params.append(stage)
        if source and source != "all":
            query += " AND source = ?"
            params.append(source)
        if search:
            query += " AND (name LIKE ? OR email LIKE ? OR company LIKE ?)"
            params.extend([f"%{search}%"] * 3)
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        return [dict(r) for r in db.execute(query, params).fetchall()]


def get_leads_by_stage():
    with get_db() as db:
        rows = db.execute(
            "SELECT stage, COUNT(*) as count, SUM(value) as total_value FROM leads GROUP BY stage"
        ).fetchall()
        return {r["stage"]: {"count": r["count"], "total_value": r["total_value"] or 0} for r in rows}


# --- Events / Follow-ups ---

def schedule_event(lead_id, event_type, channel, subject, body, scheduled_at):
    now = datetime.now().isoformat()
    with get_db() as db:
        cursor = db.execute(
            """INSERT INTO events (lead_id, type, channel, subject, body, scheduled_at, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (lead_id, event_type, channel, subject, body, scheduled_at, now),
        )
        return cursor.lastrowid


def get_pending_events(limit=50):
    now = datetime.now().isoformat()
    with get_db() as db:
        rows = db.execute(
            """SELECT e.*, l.name as lead_name, l.email as lead_email, l.phone as lead_phone
               FROM events e JOIN leads l ON e.lead_id = l.id
               WHERE e.status = 'pending' AND e.scheduled_at <= ?
               ORDER BY e.scheduled_at ASC LIMIT ?""",
            (now, limit),
        ).fetchall()
        return [dict(r) for r in rows]


def get_upcoming_events(days=7, limit=50):
    now = datetime.now().isoformat()
    future = (datetime.now() + timedelta(days=days)).isoformat()
    with get_db() as db:
        rows = db.execute(
            """SELECT e.*, l.name as lead_name, l.email as lead_email
               FROM events e JOIN leads l ON e.lead_id = l.id
               WHERE e.status = 'pending' AND e.scheduled_at BETWEEN ? AND ?
               ORDER BY e.scheduled_at ASC LIMIT ?""",
            (now, future, limit),
        ).fetchall()
        return [dict(r) for r in rows]


def mark_event_executed(event_id):
    now = datetime.now().isoformat()
    with get_db() as db:
        db.execute(
            "UPDATE events SET status = 'sent', executed_at = ? WHERE id = ?",
            (now, event_id),
        )


def get_events_for_lead(lead_id):
    with get_db() as db:
        rows = db.execute(
            "SELECT * FROM events WHERE lead_id = ? ORDER BY scheduled_at ASC",
            (lead_id,),
        ).fetchall()
        return [dict(r) for r in rows]


# --- Activity Log ---

def log_activity(lead_id, action, details=None):
    now = datetime.now().isoformat()
    with get_db() as db:
        db.execute(
            "INSERT INTO activity_log (lead_id, action, details, timestamp) VALUES (?, ?, ?, ?)",
            (lead_id, action, details, now),
        )


def get_activity_log(lead_id=None, limit=50):
    with get_db() as db:
        if lead_id:
            rows = db.execute(
                "SELECT * FROM activity_log WHERE lead_id = ? ORDER BY timestamp DESC LIMIT ?",
                (lead_id, limit),
            ).fetchall()
        else:
            rows = db.execute(
                "SELECT a.*, l.name as lead_name FROM activity_log a LEFT JOIN leads l ON a.lead_id = l.id ORDER BY a.timestamp DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]


# --- Dashboard Stats ---

def get_dashboard_stats():
    with get_db() as db:
        total = db.execute("SELECT COUNT(*) as c FROM leads").fetchone()["c"]
        by_stage = get_leads_by_stage()
        won = by_stage.get("won", {"count": 0, "total_value": 0})
        pipeline_value = sum(
            d["total_value"] for k, d in by_stage.items() if k not in ("won", "lost")
        )

        # This week's new leads
        week_ago = (datetime.now() - timedelta(days=7)).isoformat()
        new_this_week = db.execute(
            "SELECT COUNT(*) as c FROM leads WHERE created_at >= ?", (week_ago,)
        ).fetchone()["c"]

        # Conversion rate
        total_closed = won["count"] + by_stage.get("lost", {"count": 0})["count"]
        conversion_rate = (won["count"] / total_closed * 100) if total_closed > 0 else 0

        # Events stats
        pending_events = db.execute(
            "SELECT COUNT(*) as c FROM events WHERE status = 'pending'"
        ).fetchone()["c"]
        sent_events = db.execute(
            "SELECT COUNT(*) as c FROM events WHERE status = 'sent'"
        ).fetchone()["c"]

        # Source breakdown
        sources = db.execute(
            "SELECT source, COUNT(*) as count FROM leads GROUP BY source ORDER BY count DESC"
        ).fetchall()

        return {
            "total_leads": total,
            "new_this_week": new_this_week,
            "pipeline_value": pipeline_value,
            "won_count": won["count"],
            "won_value": won["total_value"],
            "conversion_rate": conversion_rate,
            "by_stage": by_stage,
            "pending_events": pending_events,
            "sent_events": sent_events,
            "sources": [dict(r) for r in sources],
        }
