"""
seed_data.py — Populate PricePulse DB with realistic sample data.

Run from the backend/ directory:
    python seed_data.py
"""

import os
import sys
import random
import sqlite3
from datetime import date, timedelta

# Make sure we import from the same directory
sys.path.insert(0, os.path.dirname(__file__))

from database import init_db, get_db
from models.user import User

random.seed(42)

# ---------------------------------------------------------------------------
# Reference data
# ---------------------------------------------------------------------------

CATEGORIES = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books", "Toys", "Food", "Beauty"]

PRODUCTS = [
    # (name, category, cost, current_price)
    ("Wireless Earbuds Pro", "Electronics", 25.00, 79.99),
    ("Smart Watch Series 5", "Electronics", 80.00, 199.99),
    ("Bluetooth Speaker", "Electronics", 18.00, 49.99),
    ("USB-C Hub 7-in-1", "Electronics", 12.00, 34.99),
    ("Mechanical Keyboard", "Electronics", 45.00, 119.99),
    ("Running Shoes X200", "Sports", 28.00, 89.99),
    ("Yoga Mat Premium", "Sports", 10.00, 29.99),
    ("Protein Powder 2kg", "Food", 20.00, 54.99),
    ("Resistance Bands Set", "Sports", 5.00, 19.99),
    ("Cycling Helmet", "Sports", 22.00, 64.99),
    ("Cotton T-Shirt Pack", "Clothing", 8.00, 24.99),
    ("Denim Jeans Slim Fit", "Clothing", 15.00, 49.99),
    ("Winter Jacket Pro", "Clothing", 40.00, 129.99),
    ("Python Programming Book", "Books", 10.00, 34.99),
    ("Machine Learning Guide", "Books", 12.00, 39.99),
    ("Garden Hose 50ft", "Home & Garden", 14.00, 39.99),
    ("LED Grow Light", "Home & Garden", 20.00, 59.99),
    ("LEGO City Set", "Toys", 25.00, 69.99),
    ("Face Moisturizer SPF50", "Beauty", 6.00, 24.99),
    ("Vitamin C Serum", "Beauty", 5.00, 19.99),
]

COMPETITORS = ["Amazon", "Walmart", "BestBuy", "Target", "Costco"]

CHANNELS = ["online", "mobile", "in-store"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def rand_competitor_price(cost, current):
    """Return a price ±20% around current."""
    factor = random.uniform(0.80, 1.20)
    return round(current * factor, 2)


def rand_units(inventory_factor=1.0):
    return max(1, int(random.gauss(15, 8) * inventory_factor))


# ---------------------------------------------------------------------------
# Main seed
# ---------------------------------------------------------------------------

def seed():
    print("Initialising database …")
    init_db()

    conn = get_db()

    # ---- Admin user ----------------------------------------------------------
    if not User.get_by_username("admin"):
        User.create("admin", "admin@pricepulse.io", "admin1234", role="admin")
        print("Created admin user (admin / admin1234)")
    else:
        print("Admin user already exists.")

    if not User.get_by_username("demo"):
        User.create("demo", "demo@pricepulse.io", "demo1234")
        print("Created demo user (demo / demo1234)")

    # ---- Products ------------------------------------------------------------
    product_ids = []
    for name, category, cost, price in PRODUCTS:
        row = conn.execute("SELECT id FROM products WHERE name = ?", (name,)).fetchone()
        if row:
            product_ids.append(row["id"])
            continue
        cur = conn.execute(
            """INSERT INTO products (name, category, current_price, cost_price,
               min_price, max_price, inventory, sku)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                name, category, price, cost,
                round(cost * 1.10, 2),   # min = 10% margin
                round(price * 1.50, 2),  # max = 50% above current
                random.randint(50, 500),
                f"SKU-{abs(hash(name)) % 100000:05d}",
            ),
        )
        product_ids.append(cur.lastrowid)
    conn.commit()
    print(f"Seeded {len(product_ids)} products.")

    # ---- Competitor prices ---------------------------------------------------
    existing_comp = conn.execute("SELECT COUNT(*) AS n FROM competitor_prices").fetchone()["n"]
    if existing_comp == 0:
        for pid in product_ids:
            row = conn.execute("SELECT current_price, cost_price FROM products WHERE id=?", (pid,)).fetchone()
            cost, current = row["cost_price"], row["current_price"]
            for comp in COMPETITORS:
                conn.execute(
                    """INSERT INTO competitor_prices (product_id, competitor_name, price)
                       VALUES (?, ?, ?)""",
                    (pid, comp, rand_competitor_price(cost, current)),
                )
        conn.commit()
        print(f"Seeded competitor prices ({len(product_ids) * len(COMPETITORS)} entries).")
    else:
        print("Competitor prices already seeded.")

    # ---- Sales records (200 spread over last 90 days) -----------------------
    existing_sales = conn.execute("SELECT COUNT(*) AS n FROM sales_records").fetchone()["n"]
    if existing_sales < 200:
        today = date.today()
        records_added = 0
        for _ in range(200 - existing_sales):
            pid = random.choice(product_ids)
            row = conn.execute("SELECT current_price, cost_price FROM products WHERE id=?", (pid,)).fetchone()
            sale_price = round(row["current_price"] * random.uniform(0.85, 1.05), 2)
            cost = row["cost_price"]
            units = rand_units()
            revenue = round(sale_price * units, 2)
            profit = round((sale_price - cost) * units, 2)
            sale_date = (today - timedelta(days=random.randint(0, 89))).isoformat()
            channel = random.choice(CHANNELS)
            conn.execute(
                """INSERT INTO sales_records
                   (product_id, units_sold, sale_price, revenue, profit, sale_date, channel)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (pid, units, sale_price, revenue, profit, sale_date, channel),
            )
            records_added += 1
        conn.commit()
        print(f"Added {records_added} sales records.")
    else:
        print("Sales records already seeded.")

    conn.close()
    print("Done! Database seeded successfully.")


if __name__ == "__main__":
    seed()
