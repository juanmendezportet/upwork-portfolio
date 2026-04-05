"""
Seed the database with 3 days of realistic fake order history.
Run this once to populate the demo dashboard.
"""

import random
from datetime import datetime, timedelta
from config import ITEM_LOOKUP, ITEM_DISPLAY_NAMES, BAKERY
import database as db

# Dominican names for realism
FIRST_NAMES = [
    "María", "José", "Carlos", "Ana", "Luis", "Carmen", "Juan", "Rosa",
    "Pedro", "Laura", "Miguel", "Sofía", "Rafael", "Daniela", "Francisco",
    "Gabriela", "Antonio", "Valentina", "Manuel", "Isabella",
]

LAST_NAMES = [
    "Pérez", "Rodríguez", "Gómez", "Martínez", "García", "López",
    "Hernández", "Díaz", "Morales", "Reyes", "Santos", "Castillo",
    "Cruz", "Ramírez", "Torres", "Vásquez", "Medina", "Jiménez",
]

# Weighted item popularity (some items sell more)
POPULAR_ITEMS = [
    ("croissant", 5), ("cappuccino", 5), ("latte", 4), ("iced_coffee", 4),
    ("pain_au_chocolat", 3), ("tres_leches_slice", 3), ("breakfast_combo", 4),
    ("cinnamon_roll", 2), ("guava_pastry", 3), ("cheesecake_slice", 2),
    ("chocolate_cake_slice", 2), ("afternoon_combo", 3), ("espresso", 3),
    ("fresh_juice", 2), ("hot_chocolate", 1), ("cheese_danish", 2),
    ("carrot_cake_slice", 1),
]

WEIGHTED_ITEMS = []
for item_key, weight in POPULAR_ITEMS:
    WEIGHTED_ITEMS.extend([item_key] * weight)

STATUSES_COMPLETE = ["preparing", "ready", "delivered"]


def generate_phone():
    return f"+1809{random.randint(1000000, 9999999)}"


def seed(days=3, orders_per_day_range=(12, 25)):
    db.init_db()

    # Check if already seeded
    stats = db.get_dashboard_stats(days=30)
    if stats["total_orders"] > 10:
        print("Database already has data. Delete orders.db to re-seed.")
        return

    now = datetime.now()
    customers_created = []

    for day_offset in range(days, 0, -1):
        day = now - timedelta(days=day_offset)
        num_orders = random.randint(*orders_per_day_range)

        for _ in range(num_orders):
            # Create or reuse customer
            if customers_created and random.random() < 0.3:
                customer = random.choice(customers_created)
            else:
                phone = generate_phone()
                name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
                customer = db.get_or_create_customer(phone, name)
                customers_created.append(customer)

            # Create order at random hour (7 AM - 8 PM, weighted toward morning/lunch)
            hour = random.choices(
                range(7, 21),
                weights=[8, 10, 6, 5, 4, 7, 8, 5, 4, 3, 3, 2, 2, 1],
            )[0]
            minute = random.randint(0, 59)
            order_time = day.replace(hour=hour, minute=minute, second=random.randint(0, 59))

            # Create order
            order_id = db.create_order(customer["id"])

            # Add 1-4 items
            num_items = random.choices([1, 2, 3, 4], weights=[3, 5, 2, 1])[0]
            chosen_items = random.sample(WEIGHTED_ITEMS, min(num_items, len(set(WEIGHTED_ITEMS))))
            seen = set()
            for item_key in chosen_items:
                if item_key in seen:
                    continue
                seen.add(item_key)
                item = ITEM_LOOKUP[item_key]
                qty = random.choices([1, 2, 3], weights=[7, 3, 1])[0]
                db.add_item_to_order(
                    order_id, item_key, ITEM_DISPLAY_NAMES[item_key], item["price"], qty
                )

            # Set timestamps and status
            with db.get_db() as conn:
                conn.execute(
                    "UPDATE orders SET created_at=?, updated_at=? WHERE id=?",
                    (order_time.isoformat(), order_time.isoformat(), order_id),
                )

                # Most past orders are delivered, some preparing/ready for today
                if day_offset > 0:
                    status = "delivered"
                    confirm_time = order_time + timedelta(minutes=random.randint(1, 3))
                    complete_time = order_time + timedelta(minutes=random.randint(20, 45))
                    conn.execute(
                        "UPDATE orders SET status=?, confirmed_at=?, completed_at=?, updated_at=? WHERE id=?",
                        (status, confirm_time.isoformat(), complete_time.isoformat(), complete_time.isoformat(), order_id),
                    )
                else:
                    # Today: mix of statuses
                    status = random.choices(
                        ["pending", "preparing", "ready", "delivered"],
                        weights=[2, 3, 2, 5],
                    )[0]
                    confirm_time = order_time + timedelta(minutes=random.randint(1, 3))
                    conn.execute(
                        "UPDATE orders SET status=?, confirmed_at=?, updated_at=? WHERE id=?",
                        (status, confirm_time.isoformat(), confirm_time.isoformat(), order_id),
                    )
                    if status == "delivered":
                        complete_time = order_time + timedelta(minutes=random.randint(20, 45))
                        conn.execute(
                            "UPDATE orders SET completed_at=?, updated_at=? WHERE id=?",
                            (complete_time.isoformat(), complete_time.isoformat(), order_id),
                        )

                # Update customer stats
                order = db.get_order(order_id)
                if order and status != "cancelled":
                    conn.execute(
                        "UPDATE customers SET total_orders = total_orders + 1, total_spent = total_spent + ?, first_seen = MIN(first_seen, ?) WHERE id = ?",
                        (order["total"], order_time.isoformat(), customer["id"]),
                    )

    total = db.get_dashboard_stats(days=30)
    print(f"✅ Seeded {total['total_orders']} orders across {len(customers_created)} customers")
    print(f"   Revenue: {BAKERY['currency']}{total['total_revenue']:,.0f}")


if __name__ == "__main__":
    seed()
