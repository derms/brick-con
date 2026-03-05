# Zero to Hero: Post-Acquisition Data Unification

Your company **Meridian Commerce** just acquired **Apex Retail**. Both sell the same types of products to consumers, but their data models are completely different. Meridian's data lives in Databricks Lakebase. Apex's data lives in Snowflake.

Your job: unify both into a single common data model on Databricks so leadership can see the combined picture.

## The Problem

| | Meridian Commerce (yours) | Apex Retail (acquired) |
|---|---|---|
| **Platform** | Databricks Lakebase | Snowflake |
| **Customers table** | `customers` (customer_id, first_name, last_name, email, region) | `clients` (client_code, full_name, contact_email, client_type, territory_code) |
| **Orders table** | `orders` (order_id, customer_id, order_date, total_amount, status) | `purchase_orders` (po_number, client_code, purchase_date, order_total, currency, po_status) |
| **Products table** | `products` (product_id, name, category, price, cost) | `inventory_items` (sku, item_description, department, retail_price, wholesale_cost, supplier_id) |
| **Naming style** | snake_case, descriptive | Abbreviated, legacy codes |
| **Currency** | USD only | Multi-currency (USD, EUR, GBP) |
| **IDs** | Sequential integers | Alphanumeric codes (APX-CUST-0001) |

Same business domain. Completely different schemas.

## What This Demo Does

1. **Creates both datasets** -- Meridian data in Lakebase, Apex data in Snowflake (or simulated in a second Databricks schema)
2. **Connects the sources** -- Lakebase native + Snowflake via query federation
3. **Builds a common model** -- NRF-aligned star schema that merges both customer bases, product catalogs, and order histories
4. **Deploys pipelines** -- Bronze/silver/gold medallion architecture
5. **Creates analytics** -- Dashboard + Genie Space over the unified gold layer
6. **Generates insights** -- 10 key findings including cost synergies and combined revenue opportunities

## Prerequisites

- Databricks workspace with Unity Catalog + Lakebase
- Snowflake account (or use self-contained mode with a second Databricks schema)
- Databricks CLI v0.229.0+ authenticated
- AI Dev Kit installed

## Quick Start

```bash
cd zero-to-hero

# Step 1: Generate Meridian data in Lakebase
python3 scripts/generate_meridian_data.py --profile YOUR_PROFILE

# Step 2a: Generate Apex data in Snowflake (if you have Snowflake)
#   Run scripts/generate_apex_snowflake.sql in your Snowflake worksheet

# Step 2b: Or simulate Apex in a second Databricks schema (self-contained)
python3 scripts/generate_apex_databricks.py --profile YOUR_PROFILE

# Step 3: Run the unified model workflow
/unified-model
```

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/generate_meridian_data.py` | Creates Meridian Commerce tables in Lakebase with 500 customers, 100 products, 2000 orders |
| `scripts/generate_apex_snowflake.sql` | SQL to create Apex Retail tables in Snowflake with 300 clients, 80 items, 1500 purchase orders |
| `scripts/generate_apex_databricks.py` | Alternative: creates Apex data in a second Databricks schema (no Snowflake needed) |

## Schema Mapping Challenge

The key difficulty the plugin solves -- mapping these mismatched schemas:

```
MERIDIAN                          APEX                         UNIFIED MODEL
─────────────────────────────── ──────────────────────────── ─────────────────────
customers.customer_id        →                              dim_customer.customer_key
customers.first_name + last_name →                          dim_customer.customer_name
                                  clients.client_code      → dim_customer.customer_key
                                  clients.full_name        → dim_customer.customer_name
customers.email              →                              dim_customer.email
                                  clients.contact_email    → dim_customer.email
customers.region             →                              dim_customer.region
                                  clients.territory_code   → dim_customer.region (mapped)
customers.created_at         →                              dim_customer.signup_date
                                  clients.onboarded_date   → dim_customer.signup_date

orders.total_amount (USD)    →                              fact_orders.amount_usd
                                  purchase_orders.order_total → fact_orders.amount_usd
                                  purchase_orders.currency    (converted to USD)
```

~15% of customers exist in both systems (they were already buying from both companies before the acquisition). The model must deduplicate them.
