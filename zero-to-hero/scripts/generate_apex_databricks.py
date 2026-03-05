#!/usr/bin/env python3
"""Generate Apex Retail data in a second Databricks schema (self-contained mode).

Simulates the acquired company's Snowflake data without needing actual Snowflake.
Creates catalog `apex_retail`, schema `operations`, and populates:
  - clients (300 rows -- ~45 overlap with Meridian by email)
  - inventory_items (80 rows)
  - purchase_orders (1500 rows)
  - po_line_items (3500 rows)

Usage:
    python3 generate_apex_databricks.py --profile YOUR_PROFILE [--catalog apex_retail]

Run generate_meridian_data.py first to generate overlap customers.
"""

import argparse
import json
import os
import random
import subprocess
import sys
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
CATALOG = "apex_retail"
SCHEMA = "operations"

TERRITORY_MAP = {
    "Northeast": "NE", "Southeast": "SE", "Midwest": "MW",
    "West": "WS", "Southwest": "SW",
}
TERRITORIES = list(TERRITORY_MAP.values())
CLIENT_TYPES = ["RETAIL", "WHOLESALE", "ENTERPRISE"]
ACCT_STATUSES = ["ACTIVE", "ACTIVE", "ACTIVE", "ACTIVE", "INACTIVE", "SUSPENDED"]
CURRENCIES = ["USD", "USD", "USD", "EUR", "GBP"]
PO_STATUSES = ["FULFILLED", "FULFILLED", "FULFILLED", "PENDING", "BACKORDERED", "CANCELLED", "REFUNDED"]
SHIPPING_METHODS = ["STANDARD", "STANDARD", "EXPRESS", "OVERNIGHT", "PICKUP"]

DEPARTMENTS = {
    "Technology": ["Audio", "Wearables", "Computing", "Accessories", "Security", "IoT"],
    "Food & Bev": ["Hot Beverages", "Cold Beverages", "Snacks", "Health & Wellness"],
    "Lifestyle": ["Fitness", "Footwear", "Hydration", "Outdoor", "Cycling"],
    "Fashion": ["Tops", "Outerwear", "Bottoms", "Basics", "Accessories"],
    "Home": ["Air Quality", "Lighting", "Bedding", "Kitchen", "Decor"],
}

SUPPLIERS = [
    ("SUP-101", "TechSource Inc"), ("SUP-102", "GlobalDigital Ltd"), ("SUP-103", "SecureVision Corp"),
    ("SUP-201", "BeanOrigin Co"), ("SUP-202", "NutriPure Labs"), ("SUP-203", "ActiveFuel Foods"),
    ("SUP-301", "ZenGear Ltd"), ("SUP-302", "IronForge Athletics"), ("SUP-303", "PaceForce Shoes"),
    ("SUP-401", "ThreadWorks Fashion"), ("SUP-402", "StormWear Ltd"), ("SUP-403", "BasicWear Corp"),
    ("SUP-501", "CleanAire Systems"), ("SUP-502", "BrightHome Tech"), ("SUP-503", "LuxSleep Co"),
]

ORIGINS = ["CHN", "USA", "KOR", "TWN", "VNM", "IND", "PRT", "BGD", "EGY", "COL", "DEU", "JPN"]

FIRST_NAMES = [
    "Sarah", "Marcus", "Elena", "Takeshi", "Maria", "Henrik", "Priya", "Jean-Pierre",
    "Olivia", "Ahmed", "Lisa", "Roberto", "Ingrid", "Kwame", "Natasha", "Yuki",
    "Amara", "Sven", "Mei", "Carlos", "Fatima", "Hans", "Anya", "Diego",
    "Chiara", "Liam", "Nadia", "Omar", "Sofia", "Viktor", "Zara", "Felix",
    "Isla", "Raj", "Chloe", "Mateo", "Eva", "Noah", "Aria", "Kai",
]

LAST_NAMES = [
    "Mitchell", "Webb", "Kovalenko", "Yamamoto", "Santos", "Larsson", "Nair", "Dubois",
    "Chen", "Hassan", "Park", "Vega", "Muller", "Asante", "Ivanova", "Tanaka",
    "Okafor", "Johansson", "Liu", "Mendez", "Al-Rashid", "Weber", "Petrova", "Rivera",
    "Rossi", "O'Brien", "Kozlov", "Hamid", "Andersson", "Novak", "Bianchi", "Schmidt",
    "MacLeod", "Patel", "Durand", "Garcia", "Popov", "Nakamura", "Bergstrom", "Costa",
]

DISCOUNT_CODES = [None, None, None, None, "WELCOME10", "BULK20", "ENT15", "ENT25", "LOYALTY5", "NEW10", "FLASH15"]

EXCHANGE_RATES = {"USD": 1.0, "EUR": 1.085, "GBP": 1.27}

PRODUCT_NAMES = [
    "ProTech Wireless Earbuds", "SmartWatch Pulse 3", "UltraTab 10\" Display",
    "PowerStation 20K mAh", "HomeCam 360 Security", "Organic Ground Coffee 1kg",
    "Premium Protein Mix", "Cold Brew Variety 6pk", "Trail Fuel Energy Bars 12pk",
    "Bamboo Yoga Mat Pro", "Adjustable Dumbbell Set 25kg", "Trail Runner GTX",
    "Insulated Water Bottle 1L", "Merino Blend Pullover", "All-Season Parka",
    "Stretch Performance Chinos", "Classic Cotton Tee 3pk", "HEPA Air Purifier Compact",
    "Smart LED Bulb Kit 6pk", "Egyptian Cotton Sheet Set", "Noise Cancel Headphones",
    "Portable Speaker Mini", "USB-C Hub Dock", "Mesh Running Vest",
    "Carbon Fiber Bike Lock", "Camping Hammock", "Resistance Band Pro Set",
]


def get_warehouse_id(profile: str) -> str:
    """Get the first available SQL warehouse ID."""
    cmd = ["databricks", "warehouses", "list", "--profile", profile, "--output", "json"]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if result.returncode == 0:
        warehouses = json.loads(result.stdout)
        if warehouses:
            return warehouses[0]["id"]
    print("  ERROR: No SQL warehouse found. Create one first.", file=sys.stderr)
    sys.exit(1)


_warehouse_id: str = ""


def run_sql(profile: str, sql: str, timeout: int = 50) -> dict:
    """Execute SQL via Databricks CLI."""
    wait = min(timeout, 50)  # Starter warehouses cap at 50s
    payload = {"statement": sql, "warehouse_id": _warehouse_id, "wait_timeout": f"{wait}s", "on_wait_timeout": "CANCEL"}
    cmd = ["databricks", "api", "post", "/api/2.0/sql/statements", "--profile", profile, "--json", json.dumps(payload)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 10)
    if result.returncode != 0:
        print(f"  ERROR: {result.stderr.strip()}", file=sys.stderr)
        return {}
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return {}


def load_overlap_customers() -> list[dict]:
    """Load overlap customers from Meridian generation."""
    overlap_file = os.path.join(os.path.dirname(__file__), ".meridian_overlap.json")
    if os.path.exists(overlap_file):
        with open(overlap_file) as f:
            return json.load(f)
    print("  Warning: No overlap file found. Run generate_meridian_data.py first for realistic overlap.")
    return []


def generate_clients(n: int = 300) -> list[dict]:
    """Generate Apex client records with ~15% overlap with Meridian."""
    clients = []
    used_emails = set()
    overlap = load_overlap_customers()
    base_date = datetime(2019, 6, 1)

    # First, create overlapping clients (same email, different everything else)
    for i, oc in enumerate(overlap):
        code = f"APX-C-{i+1:04d}"
        territory = TERRITORY_MAP.get(oc.get("region", ""), random.choice(TERRITORIES))
        clients.append({
            "client_code": code,
            "full_name": f"{oc['first_name']} {oc['last_name']}",
            "contact_email": oc["email"],
            "phone_number": f"+1-{random.randint(200,999)}-555-{random.randint(1000,9999)}",
            "client_type": random.choice(CLIENT_TYPES),
            "territory_code": territory,
            "acct_status": "ACTIVE",
            "onboarded_date": (base_date + timedelta(days=random.randint(0, 1200))).strftime("%Y-%m-%d"),
            "credit_limit": round(random.choice([2000, 3000, 5000, 10000, 15000, 25000, 50000, 75000]), 2),
            "preferred_currency": random.choice(CURRENCIES),
        })
        used_emails.add(oc["email"])

    # Fill remaining with unique clients
    start_idx = len(overlap) + 1
    for i in range(start_idx, n + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        email_base = f"{first.lower()}.{last.lower()[0]}"
        email = f"{email_base}@email.com"
        suffix = 1
        while email in used_emails:
            email = f"{email_base}{suffix}@email.com"
            suffix += 1
        used_emails.add(email)

        code = f"APX-C-{i:04d}"
        clients.append({
            "client_code": code,
            "full_name": f"{first} {last}",
            "contact_email": email,
            "phone_number": f"+1-{random.randint(200,999)}-555-{random.randint(1000,9999)}",
            "client_type": random.choice(CLIENT_TYPES),
            "territory_code": random.choice(TERRITORIES),
            "acct_status": random.choice(ACCT_STATUSES),
            "onboarded_date": (base_date + timedelta(days=random.randint(0, 1500))).strftime("%Y-%m-%d"),
            "credit_limit": round(random.choice([2000, 3000, 5000, 10000, 15000, 25000, 50000, 75000]), 2),
            "preferred_currency": random.choice(CURRENCIES),
        })

    return clients


def generate_inventory_items(n: int = 80) -> list[dict]:
    """Generate Apex inventory items."""
    items = []
    for i in range(1, n + 1):
        dept = random.choice(list(DEPARTMENTS.keys()))
        item_class = random.choice(DEPARTMENTS[dept])
        supplier = random.choice(SUPPLIERS)
        retail = round(random.uniform(14.99, 499.99), 2)
        wholesale = round(retail * random.uniform(0.28, 0.55), 2)

        name = random.choice(PRODUCT_NAMES) if i <= len(PRODUCT_NAMES) else f"{dept} Item {i}"
        items.append({
            "sku": f"APX-SKU-{i:04d}",
            "item_description": name,
            "department": dept,
            "item_class": item_class,
            "retail_price": retail,
            "wholesale_cost": wholesale,
            "supplier_id": supplier[0],
            "supplier_name": supplier[1],
            "country_of_origin": random.choice(ORIGINS),
            "weight_kg": round(random.uniform(0.1, 25.0), 2),
            "is_discontinued": random.random() < 0.06,
        })
    return items


def generate_purchase_orders(clients: list, items: list, n: int = 1500) -> tuple[list, list]:
    """Generate Apex purchase orders and line items."""
    orders = []
    line_items = []
    line_id = 1
    start_date = datetime(2024, 1, 1)

    for i in range(1, n + 1):
        client = random.choice(clients)
        po_date = start_date + timedelta(days=random.randint(0, 420))
        currency = client["preferred_currency"]
        rate = EXCHANGE_RATES.get(currency, 1.0) + random.uniform(-0.02, 0.02)

        num_lines = random.choices([1, 2, 3, 4, 5], weights=[35, 30, 20, 10, 5])[0]
        order_items = random.sample(items, min(num_lines, len(items)))

        order_total = 0.0
        for item in order_items:
            qty = random.randint(1, 8) if client["client_type"] == "WHOLESALE" else random.randint(1, 3)
            line_amount = round(item["retail_price"] * qty, 2)
            disc_code = random.choice(DISCOUNT_CODES)
            disc_amt = round(line_amount * 0.1, 2) if disc_code else 0

            line_items.append({
                "line_id": line_id,
                "po_number": f"PO-2024-{i:05d}",
                "sku": item["sku"],
                "qty_ordered": qty,
                "unit_cost": item["retail_price"],
                "line_amount": line_amount,
                "discount_code": disc_code,
                "discount_amount": disc_amt,
            })
            order_total += line_amount - disc_amt
            line_id += 1

        status = random.choice(PO_STATUSES)
        fulfillment = None
        if status == "FULFILLED":
            fulfillment = (po_date + timedelta(days=random.randint(1, 7))).strftime("%Y-%m-%d")

        orders.append({
            "po_number": f"PO-2024-{i:05d}",
            "client_code": client["client_code"],
            "purchase_date": po_date.strftime("%Y-%m-%d"),
            "order_total": round(order_total, 2),
            "currency": currency,
            "exchange_rate_usd": round(rate, 4),
            "po_status": status,
            "fulfillment_date": fulfillment,
            "shipping_method": random.choice(SHIPPING_METHODS),
            "notes": None,
        })

    return orders, line_items


def escape_sql_str(v) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def bulk_insert_sql(table: str, rows: list[dict], batch_size: int = 50) -> list[str]:
    if not rows:
        return []
    columns = list(rows[0].keys())
    col_list = ", ".join(columns)
    statements = []
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i + batch_size]
        values = []
        for row in batch:
            vals = ", ".join(escape_sql_str(row[c]) for c in columns)
            values.append(f"({vals})")
        statements.append(f"INSERT INTO {table} ({col_list}) VALUES\n" + ",\n".join(values))
    return statements


def main():
    parser = argparse.ArgumentParser(description="Generate Apex Retail data in Databricks (self-contained mode)")
    parser.add_argument("--profile", default="DEFAULT", help="Databricks CLI profile")
    parser.add_argument("--catalog", default=CATALOG, help="Target catalog name")
    args = parser.parse_args()

    catalog = args.catalog
    profile = args.profile

    global _warehouse_id
    _warehouse_id = get_warehouse_id(profile)

    print("=== Generating Apex Retail Data (Databricks self-contained mode) ===")
    print(f"Profile:   {profile}")
    print(f"Warehouse: {_warehouse_id}")
    print(f"Target:    {catalog}.{SCHEMA}")
    print()

    # 1. Create catalog and schema
    print("[1/5] Creating catalog and schema...")
    run_sql(profile, f"CREATE CATALOG IF NOT EXISTS {catalog}")
    run_sql(profile, f"CREATE SCHEMA IF NOT EXISTS {catalog}.{SCHEMA}")
    print(f"  Created {catalog}.{SCHEMA}")

    # 2. Create tables (Apex's schema style)
    print("[2/5] Creating tables...")

    run_sql(profile, f"""
        CREATE OR REPLACE TABLE {catalog}.{SCHEMA}.clients (
            client_code VARCHAR(20),
            full_name VARCHAR(200),
            contact_email VARCHAR(200),
            phone_number VARCHAR(30),
            client_type VARCHAR(20),
            territory_code VARCHAR(10),
            acct_status VARCHAR(10),
            onboarded_date DATE,
            credit_limit DECIMAL(12,2),
            preferred_currency VARCHAR(3)
        )
    """)

    run_sql(profile, f"""
        CREATE OR REPLACE TABLE {catalog}.{SCHEMA}.inventory_items (
            sku VARCHAR(20),
            item_description VARCHAR(300),
            department VARCHAR(50),
            item_class VARCHAR(50),
            retail_price DECIMAL(10,2),
            wholesale_cost DECIMAL(10,2),
            supplier_id VARCHAR(20),
            supplier_name VARCHAR(100),
            country_of_origin VARCHAR(3),
            weight_kg DECIMAL(6,2),
            is_discontinued BOOLEAN
        )
    """)

    run_sql(profile, f"""
        CREATE OR REPLACE TABLE {catalog}.{SCHEMA}.purchase_orders (
            po_number VARCHAR(20),
            client_code VARCHAR(20),
            purchase_date DATE,
            order_total DECIMAL(12,2),
            currency VARCHAR(3),
            exchange_rate_usd DECIMAL(8,4),
            po_status VARCHAR(20),
            fulfillment_date DATE,
            shipping_method VARCHAR(30),
            notes VARCHAR(500)
        )
    """)

    run_sql(profile, f"""
        CREATE OR REPLACE TABLE {catalog}.{SCHEMA}.po_line_items (
            line_id INT,
            po_number VARCHAR(20),
            sku VARCHAR(20),
            qty_ordered INT,
            unit_cost DECIMAL(10,2),
            line_amount DECIMAL(10,2),
            discount_code VARCHAR(20),
            discount_amount DECIMAL(10,2)
        )
    """)
    print("  Created: clients, inventory_items, purchase_orders, po_line_items")

    # 3. Generate data
    print("[3/5] Generating data...")
    clients = generate_clients(300)
    items = generate_inventory_items(80)
    orders, line_items = generate_purchase_orders(clients, items, 1500)
    print(f"  Generated: {len(clients)} clients, {len(items)} items, {len(orders)} POs, {len(line_items)} line items")

    overlap_count = len(load_overlap_customers())
    print(f"  Overlap with Meridian: {overlap_count} shared customers (by email)")

    # 4. Insert data
    print("[4/5] Inserting data (this may take a few minutes)...")

    for stmt in bulk_insert_sql(f"{catalog}.{SCHEMA}.clients", clients):
        run_sql(profile, stmt)
    print(f"  Inserted {len(clients)} clients")

    for stmt in bulk_insert_sql(f"{catalog}.{SCHEMA}.inventory_items", items):
        run_sql(profile, stmt)
    print(f"  Inserted {len(items)} inventory items")

    for stmt in bulk_insert_sql(f"{catalog}.{SCHEMA}.purchase_orders", orders):
        run_sql(profile, stmt)
    print(f"  Inserted {len(orders)} purchase orders")

    for stmt in bulk_insert_sql(f"{catalog}.{SCHEMA}.po_line_items", line_items):
        run_sql(profile, stmt)
    print(f"  Inserted {len(line_items)} PO line items")

    # 5. Summary
    print("[5/5] Done!")
    print()
    print("=== Apex Retail Data Ready ===")
    print(f"  {catalog}.{SCHEMA}.clients          : {len(clients)} rows")
    print(f"  {catalog}.{SCHEMA}.inventory_items   : {len(items)} rows")
    print(f"  {catalog}.{SCHEMA}.purchase_orders   : {len(orders)} rows")
    print(f"  {catalog}.{SCHEMA}.po_line_items     : {len(line_items)} rows")
    print()
    print("Schema differences from Meridian (this is what the plugin will resolve):")
    print("  Meridian customers.customer_id (INT)    <->  Apex clients.client_code (VARCHAR APX-C-XXXX)")
    print("  Meridian customers.first_name+last_name <->  Apex clients.full_name")
    print("  Meridian customers.email                <->  Apex clients.contact_email")
    print("  Meridian customers.region               <->  Apex clients.territory_code (abbreviated)")
    print("  Meridian products.product_id (INT)      <->  Apex inventory_items.sku (VARCHAR APX-SKU-XXXX)")
    print("  Meridian products.category              <->  Apex inventory_items.department")
    print("  Meridian orders.total_amount (USD)       <->  Apex purchase_orders.order_total (multi-currency)")
    print("  Meridian orders.status                  <->  Apex purchase_orders.po_status (different codes)")
    print()
    print("Next: Run /unified-model to connect both sources and build the common data model")


if __name__ == "__main__":
    main()
