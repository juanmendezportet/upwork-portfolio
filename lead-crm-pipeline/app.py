"""
LeadFlow — Lead Capture & CRM Automation Pipeline
FastAPI app serving webhook, dashboard, and API.
"""

import os
from datetime import datetime
from fastapi import FastAPI, Request, Form, Query
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import database as db
import pipeline
from config import APP, PIPELINE_STAGES, STAGE_LOOKUP, LEAD_SOURCES, SOURCE_LOOKUP, TEMPLATES

BASE_DIR = os.path.dirname(__file__)

app = FastAPI(title=APP["name"])
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

db.init_db()
with db.get_db() as _db:
    if _db.execute("SELECT COUNT(*) FROM leads").fetchone()[0] == 0:
        import seed_data
        seed_data.seed()


def render(name, request, **kwargs):
    return templates.TemplateResponse(request=request, name=name, context=kwargs)


# ─── Webhook (Lead Capture Endpoint) ────────────────────────────

@app.post("/webhook/lead")
async def capture_lead(request: Request):
    """
    Accepts leads from any source: website form, Typeform, Zapier, etc.
    Triggers the full automation pipeline.
    """
    content_type = request.headers.get("content-type", "")

    if "json" in content_type:
        data = await request.json()
    else:
        form = await request.form()
        data = dict(form)

    name = data.get("name", "Unknown")
    email = data.get("email")
    phone = data.get("phone")
    company = data.get("company")
    source = data.get("source", "website")
    value = float(data.get("value", 0))
    notes = data.get("notes")

    lead_id = db.create_lead(
        name=name, email=email, phone=phone,
        company=company, source=source, value=value, notes=notes,
    )

    # Trigger automation pipeline
    scheduled = pipeline.process_new_lead(lead_id)

    return JSONResponse({
        "status": "ok",
        "lead_id": lead_id,
        "message": f"Lead captured: {name}",
        "automations_scheduled": len(scheduled),
    })


# ─── Lead Capture Form (for demo) ───────────────────────────────

@app.get("/capture", response_class=HTMLResponse)
async def capture_form(request: Request):
    """Demo lead capture form that submits to the webhook."""
    return render("capture.html", request, app=APP, sources=LEAD_SOURCES)


# ─── Dashboard ───────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    stats = db.get_dashboard_stats()
    recent_activity = db.get_activity_log(limit=15)
    upcoming = db.get_upcoming_events(days=7)
    return render("dashboard.html", request,
        app=APP,
        stats=stats,
        stages=PIPELINE_STAGES,
        stage_lookup=STAGE_LOOKUP,
        sources=LEAD_SOURCES,
        source_lookup=SOURCE_LOOKUP,
        recent_activity=recent_activity,
        upcoming=upcoming,
        now=datetime.now(),
    )


# ─── Pipeline View ───────────────────────────────────────────────

@app.get("/pipeline", response_class=HTMLResponse)
async def pipeline_view(request: Request):
    """Kanban-style pipeline view."""
    stage_data = {}
    for s in PIPELINE_STAGES:
        leads = db.get_leads(stage=s["key"], limit=20)
        stage_data[s["key"]] = leads
    return render("pipeline.html", request,
        app=APP,
        stages=PIPELINE_STAGES,
        stage_data=stage_data,
    )


# ─── Leads List ──────────────────────────────────────────────────

@app.get("/leads", response_class=HTMLResponse)
async def leads_list(
    request: Request,
    stage: str = Query("all"),
    source: str = Query("all"),
    search: str = Query(""),
):
    leads = db.get_leads(stage=stage, source=source, search=search, limit=100)
    return render("leads.html", request,
        app=APP,
        leads=leads,
        stages=PIPELINE_STAGES,
        stage_lookup=STAGE_LOOKUP,
        sources=LEAD_SOURCES,
        source_lookup=SOURCE_LOOKUP,
        current_stage=stage,
        current_source=source,
        search=search,
    )


# ─── Lead Detail ─────────────────────────────────────────────────

@app.get("/leads/{lead_id}", response_class=HTMLResponse)
async def lead_detail(request: Request, lead_id: int):
    lead = db.get_lead(lead_id)
    if not lead:
        return RedirectResponse("/leads")
    events = db.get_events_for_lead(lead_id)
    activity = db.get_activity_log(lead_id=lead_id, limit=30)
    return render("lead_detail.html", request,
        app=APP,
        lead=lead,
        events=events,
        activity=activity,
        stages=PIPELINE_STAGES,
        stage_lookup=STAGE_LOOKUP,
        source_lookup=SOURCE_LOOKUP,
    )


@app.post("/leads/{lead_id}/stage")
async def change_stage(lead_id: int, stage: str = Form("")):
    if stage in STAGE_LOOKUP:
        db.update_lead_stage(lead_id, stage)
    return RedirectResponse(f"/leads/{lead_id}", status_code=303)


@app.post("/leads/{lead_id}/note")
async def add_note(lead_id: int, note: str = Form("")):
    if note.strip():
        lead = db.get_lead(lead_id)
        existing = lead.get("notes") or ""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        new_notes = f"[{timestamp}] {note.strip()}\n{existing}"
        db.update_lead(lead_id, notes=new_notes)
        db.log_activity(lead_id, "note_added", note.strip()[:100])
    return RedirectResponse(f"/leads/{lead_id}", status_code=303)


# ─── Process Automations (manual trigger for demo) ──────────────

@app.post("/automations/run")
async def run_automations():
    """Execute all pending scheduled events."""
    executed = pipeline.execute_pending_events()
    return {"executed": len(executed), "events": [e["id"] for e in executed]}


# ─── API ─────────────────────────────────────────────────────────

@app.get("/api/stats")
async def api_stats():
    return db.get_dashboard_stats()


@app.get("/api/leads")
async def api_leads(stage: str = "all", limit: int = 50):
    return db.get_leads(stage=stage, limit=limit)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
