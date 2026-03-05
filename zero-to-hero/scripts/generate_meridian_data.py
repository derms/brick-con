#!/usr/bin/env python3
"""Generate Meridian Commerce data in Databricks Lakebase.

Creates catalog `meridian`, schema `commerce`, and populates:
  - customers (500 rows)
  - products (100 rows)
  - orders (2000 rows)
  - order_items (5000 rows)

Usage:
    python3 generate_meridian_data.py --profile YOUR_PROFILE [--catalog meridian]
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
CATALOG = "meridian"
SCHEMA = "commerce"

REGIONS = ["Northeast", "Southeast", "Midwest", "West", "Southwest"]
STATUSES = ["completed", "shipped", "processing", "cancelled", "returned"]
PAYMENT_METHODS = ["credit_card", "debit_card", "digital_wallet", "bank_transfer"]

CATEGORIES = {
    "Electronics": ["Smartphones", "Laptops", "Tablets", "Audio", "Wearables", "Accessories"],
    "Home & Garden": ["Furniture", "Kitchen", "Lighting", "Bedding", "Decor", "Tools"],
    "Apparel": ["Men's Tops", "Women's Tops", "Bottoms", "Outerwear", "Activewear", "Accessories"],
    "Sports": ["Fitness", "Outdoor", "Water Sports", "Cycling", "Running", "Yoga"],
    "Grocery": ["Beverages", "Snacks", "Health Foods", "Cooking", "Organic", "Supplements"],
}

FIRST_NAMES = [
    "James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael", "Linda",
    "David", "Elizabeth", "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
    "Thomas", "Sarah", "Christopher", "Karen", "Daniel", "Lisa", "Matthew", "Nancy",
    "Anthony", "Betty", "Mark", "Margaret", "Donald", "Sandra", "Steven", "Ashley",
    "Andrew", "Kimberly", "Paul", "Emily", "Joshua", "Donna", "Kenneth", "Michelle",
    "Aisha", "Carlos", "Wei", "Priya", "Yuki", "Fatima", "Olga", "Hans", "Sven", "Amara",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson",
    "Chen", "Kim", "Patel", "Singh", "Nguyen", "Muller", "Fischer", "Tanaka", "Sato", "Ali",
]

BRANDS = [
    "TechNova", "HomeStyle", "ActiveLife", "PureFit", "NatureBite",
    "ChargeCo", "ComfortZone", "PeakGear", "VitalHealth", "UrbanEdge",
    "SmartLiving", "ProSport", "EcoChoice", "LuxeBasics", "FreshStart",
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


# Will be set in main()
_warehouse_id: str = ""


def run_sql(profile: str, sql: str, timeout: int = 50) -> dict:
    """Execute SQL via Databricks CLI."""
    wait = min(timeout, 50)  # Starter warehouses cap at 50s
    payload = {
        "statement": sql,
        "warehouse_id": _warehouse_id,
        "wait_timeout": f"{wait}s",
        "on_wait_timeout": "CANCEL",
    }
    cmd = [
        "databricks", "api", "post", "/api/2.0/sql/statements",
        "--profile", profile,
        "--json", json.dumps(payload),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 10)
    if result.returncode != 0:
        print(f"  ERROR: {result.stderr.strip()}", file=sys.stderr)
        return {}
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return {}


def generate_customers(n: int = 500) -> list[dict]:
    """Generate customer records."""
    customers = []
    used_emails = set()
    base_date = datetime(2019, 1, 1)

    for i in range(1, n + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        email_base = f"{first.lower()}.{last.lower()}"
        email = f"{email_base}@email.com"
        suffix = 1
        while email in used_emails:
            email = f"{email_base}{suffix}@email.com"
            suffix += 1
        used_emails.add(email)

        created = base_date + timedelta(days=random.randint(0, 1800))
        customers.append({
            "customer_id": i,
            "first_name": first,
            "last_name": last,
            "email": email,
            "phone": f"+1-{random.randint(200,999)}-{random.randint(100,999)}-{random.randint(1000,9999)}",
            "region": random.choice(REGIONS),
            "is_active": random.random() > 0.08,
            "created_at": created.strftime("%Y-%m-%d"),
        })
    return customers


def generate_products(n: int = 100) -> list[dict]:
    """Generate product records."""
    products = []
    for i in range(1, n + 1):
        category = random.choice(list(CATEGORIES.keys()))
        subcategory = random.choice(CATEGORIES[category])
        price = round(random.uniform(9.99, 599.99), 2)
        cost = round(price * random.uniform(0.3, 0.65), 2)
        products.append({
            "product_id": i,
            "name": f"{random.choice(BRANDS)} {subcategory} {'Pro' if random.random() > 0.7 else 'Standard'} {i}",
            "category": category,
            "subcategory": subcategory,
            "price": price,
            "cost": cost,
            "brand": random.choice(BRANDS),
            "is_active": random.random() > 0.05,
        })
    return products


def generate_orders(customers: list, products: list, n: int = 2000) -> tuple[list, list]:
    """Generate orders and order items."""
    orders = []
    items = []
    item_id = 1
    start_date = datetime(2024, 1, 1)

    for i in range(1, n + 1):
        cust = random.choice(customers)
        order_date = start_date + timedelta(days=random.randint(0, 420))
        num_items = random.choices([1, 2, 3, 4, 5], weights=[40, 30, 15, 10, 5])[0]
        order_products = random.sample(products, min(num_items, len(products)))

        order_total = 0.0
        for prod in order_products:
            qty = random.randint(1, 5)
            line_total = round(prod["price"] * qty, 2)
            order_total += line_total
            items.append({
                "item_id": item_id,
                "order_id": i,
                "product_id": prod["product_id"],
                "quantity": qty,
                "unit_price": prod["price"],
                "line_total": line_total,
            })
            item_id += 1

        status_weights = [50, 25, 10, 10, 5]
        orders.append({
            "order_id": i,
            "customer_id": cust["customer_id"],
            "order_date": order_date.strftime("%Y-%m-%d"),
            "total_amount": round(order_total, 2),
            "status": random.choices(STATUSES, weights=status_weights)[0],
            "payment_method": random.choice(PAYMENT_METHODS),
            "shipping_address_region": cust["region"],
        })

    return orders, items


def escape_sql_str(v) -> str:
    """Escape a value for SQL insertion."""
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def bulk_insert_sql(table: str, rows: list[dict], batch_size: int = 50) -> list[str]:
    """Generate INSERT statements in batches."""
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
    parser = argparse.ArgumentParser(description="Generate Meridian Commerce data in Lakebase")
    parser.add_argument("--profile", default="DEFAULT", help="Databricks CLI profile")
    parser.add_argument("--catalog", default=CATALOG, help="Target catalog name")
    args = parser.parse_args()

    catalog = args.catalog
    profile = args.profile

    global _warehouse_id
    _warehouse_id = get_warehouse_id(profile)

    print("=== Generating Meridian Commerce Data ===")
    print(f"Profile:   {profile}")
    print(f"Warehouse: {_warehouse_id}")
    print(f"Target:    {catalog}.{SCHEMA}")
    print()

    # 1. Create catalog and schema
    print("[1/5] Creating catalog and schema...")
    run_sql(profile, f"CREATE CATALOG IF NOT EXISTS {catalog}")
    run_sql(profile, f"CREATE SCHEMA IF NOT EXISTS {catalog}.{SCHEMA}")
    print(f"  Created {catalog}.{SCHEMA}")

    # 2. Create tables
    print("[2/5] Creating tables...")

    run_sql(profile, f"""
        CREATE OR REPLACE TABLE {catalog}.{SCHEMA}.customers (
            customer_id INT,
            first_name STRING,
            last_name STRING,
            email STRING,
            phone STRING,
            region STRING,
            is_active BOOLEAN,
            created_at DATE
        )
    """)

    run_sql(profile, f"""
        CREATE OR REPLACE TABLE {catalog}.{SCHEMA}.products (
            product_id INT,
            name STRING,
            category STRING,
            subcategory STRING,
            price DOUBLE,
            cost DOUBLE,
            brand STRING,
            is_active BOOLEAN
        )
    """)

    run_sql(profile, f"""
        CREATE OR REPLACE TABLE {catalog}.{SCHEMA}.orders (
            order_id INT,
            customer_id INT,
            order_date DATE,
            total_amount DOUBLE,
            status STRING,
            payment_method STRING,
            shipping_address_region STRING
        )
    """)

    run_sql(profile, f"""
        CREATE OR REPLACE TABLE {catalog}.{SCHEMA}.order_items (
            item_id INT,
            order_id INT,
            product_id INT,
            quantity INT,
            unit_price DOUBLE,
            line_total DOUBLE
        )
    """)
    print("  Created: customers, products, orders, order_items")

    # 3. Generate data
    print("[3/5] Generating data...")
    customers = generate_customers(500)
    products = generate_products(100)
    orders, items = generate_orders(customers, products, 2000)
    print(f"  Generated: {len(customers)} customers, {len(products)} products, {len(orders)} orders, {len(items)} items")

    # 4. Insert data
    print("[4/5] Inserting data (this may take a minute)...")

    for stmt in bulk_insert_sql(f"{catalog}.{SCHEMA}.customers", customers):
        run_sql(profile, stmt)
    print(f"  Inserted {len(customers)} customers")

    for stmt in bulk_insert_sql(f"{catalog}.{SCHEMA}.products", products):
        run_sql(profile, stmt)
    print(f"  Inserted {len(products)} products")

    for stmt in bulk_insert_sql(f"{catalog}.{SCHEMA}.orders", orders):
        run_sql(profile, stmt)
    print(f"  Inserted {len(orders)} orders")

    for stmt in bulk_insert_sql(f"{catalog}.{SCHEMA}.order_items", items):
        run_sql(profile, stmt)
    print(f"  Inserted {len(items)} order items")

    # 5. Export shared emails for Apex overlap
    print("[5/5] Exporting overlap customers...")
    # Pick ~15% of customers to also exist in Apex (simulating pre-acquisition overlap)
    overlap = random.sample(customers, int(len(customers) * 0.15))
    script_dir = os.path.dirname(os.path.abspath(__file__))
    overlap_file = os.path.join(script_dir, ".meridian_overlap.json")
    with open(overlap_file, "w") as f:
        json.dump([{"email": c["email"], "first_name": c["first_name"], "last_name": c["last_name"], "region": c["region"]} for c in overlap], f, indent=2)
    print(f"  Exported {len(overlap)} overlap customers to {overlap_file}")

    print()
    print("=== Meridian Commerce Data Ready ===")
    print(f"  {catalog}.{SCHEMA}.customers     : {len(customers)} rows")
    print(f"  {catalog}.{SCHEMA}.products       : {len(products)} rows")
    print(f"  {catalog}.{SCHEMA}.orders          : {len(orders)} rows")
    print(f"  {catalog}.{SCHEMA}.order_items     : {len(items)} rows")
    print()
    print("Next: Run generate_apex_databricks.py (or generate_apex_snowflake.sql on Snowflake)")


if __name__ == "__main__":
    main()
