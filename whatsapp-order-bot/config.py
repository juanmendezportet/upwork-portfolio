"""
La Dulce Vida — WhatsApp Order Bot Configuration
"""

BAKERY = {
    "name": "La Dulce Vida",
    "tagline": "Freshly baked happiness, delivered to your door 🥐",
    "currency": "RD$",
    "phone": "+18095551234",
    "hours": "7:00 AM – 8:00 PM",
    "delivery_fee": 150,
    "free_delivery_min": 800,
    "tax_rate": 0.18,  # ITBIS 18%
}

MENU = {
    "pastries": {
        "emoji": "🥐",
        "items": {
            "croissant": {"price": 120, "desc": "Butter croissant, freshly baked"},
            "pain_au_chocolat": {"price": 150, "desc": "Chocolate-filled croissant"},
            "cinnamon_roll": {"price": 130, "desc": "Warm cinnamon roll with cream cheese glaze"},
            "guava_pastry": {"price": 100, "desc": "Flaky pastry with guava filling"},
            "cheese_danish": {"price": 140, "desc": "Danish with cream cheese center"},
        },
    },
    "cakes": {
        "emoji": "🎂",
        "items": {
            "tres_leches_slice": {"price": 200, "desc": "Classic tres leches cake slice"},
            "chocolate_cake_slice": {"price": 220, "desc": "Rich chocolate ganache cake slice"},
            "carrot_cake_slice": {"price": 210, "desc": "Carrot cake with cream cheese frosting"},
            "cheesecake_slice": {"price": 250, "desc": "New York style cheesecake slice"},
        },
    },
    "drinks": {
        "emoji": "☕",
        "items": {
            "espresso": {"price": 80, "desc": "Single shot espresso"},
            "cappuccino": {"price": 150, "desc": "Espresso with steamed milk foam"},
            "latte": {"price": 160, "desc": "Espresso with steamed milk"},
            "iced_coffee": {"price": 140, "desc": "Cold brew over ice"},
            "fresh_juice": {"price": 120, "desc": "Orange or passion fruit juice"},
            "hot_chocolate": {"price": 130, "desc": "Rich Dominican hot chocolate"},
        },
    },
    "combos": {
        "emoji": "🎁",
        "items": {
            "breakfast_combo": {
                "price": 280,
                "desc": "Any pastry + any coffee (save RD$20)",
            },
            "afternoon_combo": {
                "price": 350,
                "desc": "Any cake slice + any drink (save RD$30)",
            },
        },
    },
}

# Display-friendly item names
ITEM_DISPLAY_NAMES = {}
for cat, data in MENU.items():
    for key, item in data["items"].items():
        ITEM_DISPLAY_NAMES[key] = key.replace("_", " ").title()

# Flat lookup: item_key -> {price, desc, category}
ITEM_LOOKUP = {}
for cat, data in MENU.items():
    for key, item in data["items"].items():
        ITEM_LOOKUP[key] = {**item, "category": cat, "key": key}

# Fuzzy match aliases (common misspellings and shortcuts)
ALIASES = {
    "croisant": "croissant",
    "pain chocolat": "pain_au_chocolat",
    "chocolate croissant": "pain_au_chocolat",
    "cinnamon": "cinnamon_roll",
    "guava": "guava_pastry",
    "danish": "cheese_danish",
    "tres leches": "tres_leches_slice",
    "chocolate cake": "chocolate_cake_slice",
    "carrot cake": "carrot_cake_slice",
    "cheesecake": "cheesecake_slice",
    "coffee": "iced_coffee",
    "juice": "fresh_juice",
    "hot choco": "hot_chocolate",
    "chocolate": "hot_chocolate",
    "breakfast": "breakfast_combo",
    "afternoon": "afternoon_combo",
    "combo": "breakfast_combo",
    "latte": "latte",
    "cappuccino": "cappuccino",
    "espresso": "espresso",
}

MESSAGES = {
    "welcome": (
        f"👋 Welcome to *{BAKERY['name']}*!\n"
        f"_{BAKERY['tagline']}_\n\n"
        "I can help you place an order. Just type:\n"
        "• *menu* — see what we have\n"
        "• *order* — start a new order\n"
        "• *hours* — our opening hours\n"
        "• *help* — see all commands"
    ),
    "menu_header": f"📋 *{BAKERY['name']} Menu*\n",
    "help": (
        "Here's what I can do:\n\n"
        "• *menu* — browse our full menu\n"
        "• *order* — start ordering\n"
        "• *add [item]* — add item to cart\n"
        "• *remove [item]* — remove from cart\n"
        "• *cart* — view your current order\n"
        "• *confirm* — place your order\n"
        "• *cancel* — cancel current order\n"
        "• *status* — check order status\n"
        "• *hours* — opening hours\n"
        "• *hi* — start over"
    ),
    "hours": (
        f"🕐 We're open *{BAKERY['hours']}*\n"
        "Monday through Saturday.\n"
        "Closed on Sundays."
    ),
    "empty_cart": "Your cart is empty! Type *menu* to see what we have, then *add [item]* to start ordering.",
    "order_confirmed": (
        "✅ *Order confirmed!*\n\n"
        "Your order number is *#{order_id}*.\n"
        "Estimated time: 25-35 minutes.\n\n"
        "We'll send you updates as your order progresses.\n"
        "Type *status* anytime to check."
    ),
    "order_cancelled": "❌ Order cancelled. Type *menu* or *order* whenever you'd like to start again!",
    "item_not_found": "🤔 I couldn't find that item. Type *menu* to see what's available.",
    "already_ordering": "You already have an active order! Type *cart* to see it, or *cancel* to start over.",
    "no_active_order": "You don't have an active order. Type *order* to start one!",
}

# Order statuses
ORDER_STATUSES = {
    "pending": {"label": "Pending", "emoji": "🟡", "color": "#f59e0b"},
    "preparing": {"label": "Preparing", "emoji": "🟠", "color": "#f97316"},
    "ready": {"label": "Ready", "emoji": "🟢", "color": "#22c55e"},
    "delivered": {"label": "Delivered", "emoji": "✅", "color": "#16a34a"},
    "cancelled": {"label": "Cancelled", "emoji": "❌", "color": "#ef4444"},
}
