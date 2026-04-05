"""
Conversation state machine for the WhatsApp order bot.

States: IDLE → ORDERING → CONFIRMING → IDLE
"""

from difflib import get_close_matches
from config import (
    MENU,
    ITEM_LOOKUP,
    ITEM_DISPLAY_NAMES,
    ALIASES,
    BAKERY,
    MESSAGES,
    ORDER_STATUSES,
)
import database as db

# In-memory session state: phone -> {state, order_id, customer_id}
sessions = {}


def get_session(phone):
    if phone not in sessions:
        sessions[phone] = {"state": "IDLE", "order_id": None, "customer_id": None}
    return sessions[phone]


def handle_message(phone, text):
    """Process an incoming message and return the bot's response."""
    text = text.strip()
    lower = text.lower()
    session = get_session(phone)

    # Log incoming message
    db.log_conversation(phone, "incoming", text)

    # Get or create customer
    customer = db.get_or_create_customer(phone)
    session["customer_id"] = customer["id"]

    # Route to handler
    response = _route(session, lower, phone)

    # Log outgoing message
    db.log_conversation(phone, "outgoing", response)

    return response


def _route(session, text, phone):
    # Global commands (work in any state)
    if text in ("hi", "hello", "hola", "hey", "start"):
        session["state"] = "IDLE"
        session["order_id"] = None
        return MESSAGES["welcome"]

    if text == "menu":
        return _format_menu()

    if text == "help":
        return MESSAGES["help"]

    if text in ("hours", "horario"):
        return MESSAGES["hours"]

    if text == "status":
        return _check_status(session)

    # State-specific routing
    if text in ("order", "start order", "ordenar"):
        return _start_order(session)

    if text.startswith("add "):
        return _add_item(session, text[4:].strip())

    if text.startswith("remove ") or text.startswith("quitar "):
        item_text = text.split(" ", 1)[1].strip()
        return _remove_item(session, item_text)

    if text in ("cart", "carrito", "my order"):
        return _show_cart(session)

    if text in ("confirm", "confirmar", "done", "checkout"):
        return _confirm_order(session)

    if text in ("cancel", "cancelar"):
        return _cancel_order(session)

    # Try to interpret as an item name (shortcut add)
    if session["state"] == "ORDERING":
        item_key = _resolve_item(text)
        if item_key:
            return _add_item(session, text)

    # Default
    return MESSAGES["help"]


def _format_menu():
    lines = [MESSAGES["menu_header"]]
    for cat, data in MENU.items():
        lines.append(f"\n{data['emoji']} *{cat.title()}*")
        for key, item in data["items"].items():
            name = ITEM_DISPLAY_NAMES[key]
            lines.append(f"  • {name} — {BAKERY['currency']}{item['price']}")
            lines.append(f"    _{item['desc']}_")
    lines.append(f"\n💡 Type *order* to start, then *add [item name]*")
    lines.append(f"🚚 Free delivery on orders over {BAKERY['currency']}{BAKERY['free_delivery_min']}")
    return "\n".join(lines)


def _start_order(session):
    if session["state"] == "ORDERING" and session["order_id"]:
        return MESSAGES["already_ordering"]

    order_id = db.create_order(session["customer_id"])
    session["state"] = "ORDERING"
    session["order_id"] = order_id

    return (
        "🛒 *New order started!*\n\n"
        "Type *add [item]* to add items.\n"
        "Examples:\n"
        "• add croissant\n"
        "• add 2 cappuccino\n"
        "• add tres leches\n\n"
        "Type *menu* to see options, *cart* to review, *confirm* when ready."
    )


def _resolve_item(text):
    """Fuzzy-match user input to a menu item key."""
    text = text.strip().lower()

    # Direct key match
    if text in ITEM_LOOKUP:
        return text

    # Alias match
    if text in ALIASES:
        return ALIASES[text]

    # Match against display names
    all_names = {v.lower(): k for k, v in ITEM_DISPLAY_NAMES.items()}
    if text in all_names:
        return all_names[text]

    # Fuzzy match against all known names + aliases
    all_candidates = list(all_names.keys()) + list(ALIASES.keys())
    matches = get_close_matches(text, all_candidates, n=1, cutoff=0.6)
    if matches:
        match = matches[0]
        if match in all_names:
            return all_names[match]
        if match in ALIASES:
            return ALIASES[match]

    return None


def _parse_quantity_and_item(text):
    """Parse '2 croissant' or 'croissant' → (quantity, item_text)."""
    parts = text.strip().split(None, 1)
    if len(parts) == 2 and parts[0].isdigit():
        return int(parts[0]), parts[1]
    return 1, text.strip()


def _add_item(session, text):
    if session["state"] != "ORDERING" or not session["order_id"]:
        return _start_order_prompt()

    quantity, item_text = _parse_quantity_and_item(text)
    item_key = _resolve_item(item_text)

    if not item_key:
        # Try the full text in case quantity parsing broke it
        item_key = _resolve_item(text)
        if item_key:
            quantity = 1

    if not item_key:
        return MESSAGES["item_not_found"]

    item = ITEM_LOOKUP[item_key]
    display_name = ITEM_DISPLAY_NAMES[item_key]
    db.add_item_to_order(session["order_id"], item_key, display_name, item["price"], quantity)

    order = db.get_order(session["order_id"])
    qty_text = f"{quantity}x " if quantity > 1 else ""
    return (
        f"✅ Added {qty_text}*{display_name}* ({BAKERY['currency']}{item['price']} each)\n\n"
        f"Cart: {order['item_count']} items — {BAKERY['currency']}{order['subtotal']:,.0f}\n"
        f"Type *add [item]* for more, *cart* to review, *confirm* to place order."
    )


def _remove_item(session, text):
    if session["state"] != "ORDERING" or not session["order_id"]:
        return MESSAGES["no_active_order"]

    item_key = _resolve_item(text)
    if not item_key:
        return MESSAGES["item_not_found"]

    removed = db.remove_item_from_order(session["order_id"], item_key)
    if not removed:
        return f"*{ITEM_DISPLAY_NAMES.get(item_key, text)}* is not in your cart."

    display_name = ITEM_DISPLAY_NAMES[item_key]
    order = db.get_order(session["order_id"])
    return (
        f"🗑️ Removed *{display_name}* from cart.\n"
        f"Cart: {order['item_count']} items — {BAKERY['currency']}{order['subtotal']:,.0f}"
    )


def _show_cart(session):
    if not session["order_id"]:
        return MESSAGES["empty_cart"]

    order = db.get_order(session["order_id"])
    if not order or not order["items"]:
        return MESSAGES["empty_cart"]

    lines = ["🛒 *Your Order:*\n"]
    for item in order["items"]:
        qty = f"{item['quantity']}x " if item["quantity"] > 1 else ""
        lines.append(
            f"  • {qty}{item['item_name']} — {BAKERY['currency']}{item['total_price']:,.0f}"
        )

    lines.append(f"\nSubtotal: {BAKERY['currency']}{order['subtotal']:,.0f}")
    lines.append(f"Tax (ITBIS 18%): {BAKERY['currency']}{order['tax']:,.0f}")
    if order["delivery_fee"] > 0:
        lines.append(f"Delivery: {BAKERY['currency']}{order['delivery_fee']:,.0f}")
        remaining = BAKERY["free_delivery_min"] - order["subtotal"]
        if remaining > 0:
            lines.append(
                f"  _Add {BAKERY['currency']}{remaining:,.0f} more for free delivery!_"
            )
    else:
        lines.append("Delivery: *FREE* ✨")
    lines.append(f"\n*Total: {BAKERY['currency']}{order['total']:,.0f}*")
    lines.append("\nType *confirm* to place order or *add [item]* for more.")
    return "\n".join(lines)


def _confirm_order(session):
    if not session["order_id"]:
        return MESSAGES["no_active_order"]

    order = db.get_order(session["order_id"])
    if not order or not order["items"]:
        return MESSAGES["empty_cart"]

    confirmed = db.confirm_order(session["order_id"])
    order_id = session["order_id"]

    session["state"] = "IDLE"
    session["order_id"] = None

    return (
        f"✅ *Order #{order_id} confirmed!*\n\n"
        f"📦 {confirmed['item_count']} items — *{BAKERY['currency']}{confirmed['total']:,.0f}*\n"
        f"⏱️ Estimated: 25–35 minutes\n\n"
        f"We'll update you as your order progresses.\n"
        f"Type *status* to check anytime."
    )


def _cancel_order(session):
    if not session["order_id"]:
        return MESSAGES["no_active_order"]

    db.cancel_order(session["order_id"])
    session["state"] = "IDLE"
    session["order_id"] = None
    return MESSAGES["order_cancelled"]


def _check_status(session):
    customer_id = session.get("customer_id")
    if not customer_id:
        return MESSAGES["no_active_order"]

    with db.get_db() as conn:
        rows = conn.execute(
            """
            SELECT id, status, item_count, total, created_at
            FROM orders
            WHERE customer_id = ? AND status IN ('preparing', 'ready')
            ORDER BY created_at DESC LIMIT 3
            """,
            (customer_id,),
        ).fetchall()

    if not rows:
        return "No active orders right now. Type *order* to place one!"

    lines = ["📋 *Your Active Orders:*\n"]
    for row in rows:
        status_info = ORDER_STATUSES[row["status"]]
        lines.append(
            f"{status_info['emoji']} Order #{row['id']} — {status_info['label']}\n"
            f"   {row['item_count']} items, {BAKERY['currency']}{row['total']:,.0f}"
        )
    return "\n".join(lines)


def _start_order_prompt():
    return "You don't have an active order. Type *order* to start one!"
