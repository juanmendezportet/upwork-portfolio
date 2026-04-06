"""
La Dulce Vida — WhatsApp Order Bot
FastAPI app serving Twilio webhook + admin panel.
"""

import os
from datetime import datetime
from fastapi import FastAPI, Request, Form, Query
from fastapi.responses import HTMLResponse, RedirectResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from twilio.twiml.messaging_response import MessagingResponse

import database as db
import bot
from config import BAKERY, ORDER_STATUSES

BASE_DIR = os.path.dirname(__file__)

app = FastAPI(title=f"{BAKERY['name']} Order Bot")
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Initialize database on startup + seed if empty
db.init_db()
with db.get_db() as _db:
    if _db.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0:
        import seed_data
        seed_data.seed()


def render(name, request, **kwargs):
    return templates.TemplateResponse(request=request, name=name, context=kwargs)


@app.get("/")
async def root():
    """Redirect to admin dashboard."""
    return RedirectResponse("/admin")


# ─── Twilio Webhook ────────────────────────────────────────────

@app.post("/webhook")
async def twilio_webhook(
    Body: str = Form(""),
    From: str = Form(""),
    To: str = Form(""),
):
    """Receive incoming WhatsApp messages from Twilio."""
    phone = From.replace("whatsapp:", "")
    message = Body.strip()

    if not message:
        return PlainTextResponse("")

    # Process through bot
    reply = bot.handle_message(phone, message)

    # Build Twilio response
    resp = MessagingResponse()
    resp.message(reply)
    return PlainTextResponse(str(resp), media_type="application/xml")


# ─── Chat Simulator (for demo without Twilio) ───────────────────

@app.get("/chat", response_class=HTMLResponse)
async def chat_page(request: Request):
    """WhatsApp-style chat simulator for portfolio demos."""
    return render("chat.html", request, bakery=BAKERY)


@app.post("/chat/send")
async def chat_send(message: str = Form("")):
    """API endpoint for chat simulator."""
    phone = "+18095550000"  # Demo user
    reply = bot.handle_message(phone, message)
    return {"reply": reply}


# ─── Admin Panel ──────────────────────���──────────────────────────

@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    """Main admin dashboard with KPIs and charts."""
    stats_today = db.get_dashboard_stats(days=1)
    stats_week = db.get_dashboard_stats(days=7)
    recent_orders = db.get_orders_list(limit=10)
    top_items = db.get_top_items(days=7)
    hourly = db.get_hourly_orders(days=1)
    customer_count = db.get_customer_count()

    return render("dashboard.html", request,
        bakery=BAKERY,
        stats_today=stats_today,
        stats_week=stats_week,
        recent_orders=recent_orders,
        top_items=top_items,
        hourly=hourly,
        customer_count=customer_count,
        statuses=ORDER_STATUSES,
        now=datetime.now(),
    )


@app.get("/admin/orders", response_class=HTMLResponse)
async def admin_orders(
    request: Request,
    status: str = Query("all"),
):
    """Orders list with filtering."""
    orders = db.get_orders_list(status=status, limit=100)
    return render("orders.html", request,
        bakery=BAKERY,
        orders=orders,
        current_status=status,
        statuses=ORDER_STATUSES,
        now=datetime.now(),
    )


@app.get("/admin/orders/{order_id}", response_class=HTMLResponse)
async def admin_order_detail(request: Request, order_id: int):
    """Single order detail view."""
    order = db.get_order(order_id)
    if not order:
        return RedirectResponse("/admin/orders")
    return render("order_detail.html", request,
        bakery=BAKERY,
        order=order,
        statuses=ORDER_STATUSES,
        now=datetime.now(),
    )


@app.post("/admin/orders/{order_id}/status")
async def update_status(order_id: int, status: str = Form("")):
    """Update order status from admin panel."""
    if status in ORDER_STATUSES:
        db.update_order_status(order_id, status)
    return RedirectResponse(f"/admin/orders/{order_id}", status_code=303)


# ─��─ API Endpoints (for AJAX) ───────────────────────────────────

@app.get("/api/stats")
async def api_stats(days: int = 1):
    return db.get_dashboard_stats(days=days)


@app.get("/api/orders")
async def api_orders(status: str = "all", limit: int = 50):
    return db.get_orders_list(status=status, limit=limit)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
