"""
Database layer — SQLite models and queries for the order bot.
"""

import sqlite3
import os
from datetime import datetime, timedelta
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), "orders.db")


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
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone TEXT UNIQUE NOT NULL,
                name TEXT,
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL,
                total_orders INTEGER DEFAULT 0,
                total_spent REAL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                subtotal REAL NOT NULL DEFAULT 0,
                tax REAL NOT NULL DEFAULT 0,
                delivery_fee REAL NOT NULL DEFAULT 0,
                total REAL NOT NULL DEFAULT 0,
                item_count INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                confirmed_at TEXT,
                completed_at TEXT,
                notes TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            );

            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                item_key TEXT NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id)
            );

            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone TEXT NOT NULL,
                direction TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
            CREATE INDEX IF NOT EXISTS idx_orders_created ON orders(created_at);
            CREATE INDEX IF NOT EXISTS idx_customers_phone ON customers(phone);
        """)


# --- Customer queries ---

def get_or_create_customer(phone, name=None):
    now = datetime.now().isoformat()
    with get_db() as db:
        row = db.execute("SELECT * FROM customers WHERE phone = ?", (phone,)).fetchone()
        if row:
            db.execute(
                "UPDATE customers SET last_seen = ? WHERE id = ?",
                (now, row["id"]),
            )
            return dict(row)
        db.execute(
            "INSERT INTO customers (phone, name, first_seen, last_seen) VALUES (?, ?, ?, ?)",
            (phone, name, now, now),
        )
        return dict(
            db.execute("SELECT * FROM customers WHERE phone = ?", (phone,)).fetchone()
        )


# --- Order queries ---

def create_order(customer_id):
    now = datetime.now().isoformat()
    with get_db() as db:
        cursor = db.execute(
            "INSERT INTO orders (customer_id, created_at, updated_at) VALUES (?, ?, ?)",
            (customer_id, now, now),
        )
        return cursor.lastrowid


def get_order(order_id):
    with get_db() as db:
        order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        if not order:
            return None
        order = dict(order)
        order["items"] = [
            dict(r)
            for r in db.execute(
                "SELECT * FROM order_items WHERE order_id = ?", (order_id,)
            ).fetchall()
        ]
        customer = db.execute(
            "SELECT * FROM customers WHERE id = ?", (order["customer_id"],)
        ).fetchone()
        order["customer"] = dict(customer) if customer else None
        return order


def get_active_order_for_customer(customer_id):
    with get_db() as db:
        row = db.execute(
            "SELECT id FROM orders WHERE customer_id = ? AND status = 'pending' ORDER BY created_at DESC LIMIT 1",
            (customer_id,),
        ).fetchone()
        if row:
            return get_order(row["id"])
        return None


def add_item_to_order(order_id, item_key, item_name, price, quantity=1):
    with get_db() as db:
        existing = db.execute(
            "SELECT * FROM order_items WHERE order_id = ? AND item_key = ?",
            (order_id, item_key),
        ).fetchone()
        if existing:
            new_qty = existing["quantity"] + quantity
            db.execute(
                "UPDATE order_items SET quantity = ?, total_price = ? WHERE id = ?",
                (new_qty, new_qty * price, existing["id"]),
            )
        else:
            db.execute(
                "INSERT INTO order_items (order_id, item_key, item_name, quantity, unit_price, total_price) VALUES (?, ?, ?, ?, ?, ?)",
                (order_id, item_key, item_name, quantity, price, quantity * price),
            )
        _recalculate_order(db, order_id)


def remove_item_from_order(order_id, item_key):
    with get_db() as db:
        deleted = db.execute(
            "DELETE FROM order_items WHERE order_id = ? AND item_key = ?",
            (order_id, item_key),
        ).rowcount
        if deleted:
            _recalculate_order(db, order_id)
        return deleted > 0


def _recalculate_order(db, order_id):
    from config import BAKERY

    items = db.execute(
        "SELECT * FROM order_items WHERE order_id = ?", (order_id,)
    ).fetchall()
    subtotal = sum(r["total_price"] for r in items)
    item_count = sum(r["quantity"] for r in items)
    tax = round(subtotal * BAKERY["tax_rate"], 2)
    delivery_fee = 0 if subtotal >= BAKERY["free_delivery_min"] else BAKERY["delivery_fee"]
    total = subtotal + tax + delivery_fee
    now = datetime.now().isoformat()
    db.execute(
        "UPDATE orders SET subtotal=?, tax=?, delivery_fee=?, total=?, item_count=?, updated_at=? WHERE id=?",
        (subtotal, tax, delivery_fee, total, item_count, now, order_id),
    )


def confirm_order(order_id):
    now = datetime.now().isoformat()
    with get_db() as db:
        db.execute(
            "UPDATE orders SET status='preparing', confirmed_at=?, updated_at=? WHERE id=?",
            (now, now, order_id),
        )
        order = get_order(order_id)
        if order:
            db.execute(
                "UPDATE customers SET total_orders = total_orders + 1, total_spent = total_spent + ? WHERE id = ?",
                (order["total"], order["customer_id"]),
            )
        return order


def cancel_order(order_id):
    now = datetime.now().isoformat()
    with get_db() as db:
        db.execute(
            "UPDATE orders SET status='cancelled', updated_at=? WHERE id=?",
            (now, order_id),
        )


def update_order_status(order_id, status):
    now = datetime.now().isoformat()
    with get_db() as db:
        extra = ""
        if status in ("delivered", "ready"):
            extra = ", completed_at=?"
            db.execute(
                f"UPDATE orders SET status=?, updated_at=?{extra} WHERE id=?",
                (status, now, now, order_id),
            )
        else:
            db.execute(
                "UPDATE orders SET status=?, updated_at=? WHERE id=?",
                (status, now, order_id),
            )


# --- Analytics queries ---

def get_dashboard_stats(days=1):
    with get_db() as db:
        since = (datetime.now() - timedelta(days=days)).isoformat()

        orders = db.execute(
            "SELECT * FROM orders WHERE created_at >= ? AND status != 'cancelled'",
            (since,),
        ).fetchall()

        total_orders = len(orders)
        total_revenue = sum(r["total"] for r in orders)
        avg_order = total_revenue / total_orders if total_orders else 0
        pending = sum(1 for r in orders if r["status"] == "pending")
        preparing = sum(1 for r in orders if r["status"] == "preparing")
        ready = sum(1 for r in orders if r["status"] == "ready")
        delivered = sum(1 for r in orders if r["status"] == "delivered")

        return {
            "total_orders": total_orders,
            "total_revenue": total_revenue,
            "avg_order": avg_order,
            "pending": pending,
            "preparing": preparing,
            "ready": ready,
            "delivered": delivered,
        }


def get_orders_list(status=None, limit=50, offset=0):
    with get_db() as db:
        if status and status != "all":
            rows = db.execute(
                "SELECT o.*, c.phone, c.name as customer_name FROM orders o JOIN customers c ON o.customer_id = c.id WHERE o.status = ? ORDER BY o.created_at DESC LIMIT ? OFFSET ?",
                (status, limit, offset),
            ).fetchall()
        else:
            rows = db.execute(
                "SELECT o.*, c.phone, c.name as customer_name FROM orders o JOIN customers c ON o.customer_id = c.id ORDER BY o.created_at DESC LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()
        return [dict(r) for r in rows]


def get_hourly_orders(days=1):
    with get_db() as db:
        since = (datetime.now() - timedelta(days=days)).isoformat()
        rows = db.execute(
            """
            SELECT strftime('%H', created_at) as hour, COUNT(*) as count, SUM(total) as revenue
            FROM orders
            WHERE created_at >= ? AND status != 'cancelled'
            GROUP BY hour ORDER BY hour
            """,
            (since,),
        ).fetchall()
        return [dict(r) for r in rows]


def get_top_items(days=7, limit=10):
    with get_db() as db:
        since = (datetime.now() - timedelta(days=days)).isoformat()
        rows = db.execute(
            """
            SELECT oi.item_name, SUM(oi.quantity) as qty, SUM(oi.total_price) as revenue
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            WHERE o.created_at >= ? AND o.status != 'cancelled'
            GROUP BY oi.item_key
            ORDER BY qty DESC LIMIT ?
            """,
            (since, limit),
        ).fetchall()
        return [dict(r) for r in rows]


def log_conversation(phone, direction, message):
    now = datetime.now().isoformat()
    with get_db() as db:
        db.execute(
            "INSERT INTO conversations (phone, direction, message, timestamp) VALUES (?, ?, ?, ?)",
            (phone, direction, message, now),
        )


def get_customer_count():
    with get_db() as db:
        row = db.execute("SELECT COUNT(*) as count FROM customers").fetchone()
        return row["count"]
