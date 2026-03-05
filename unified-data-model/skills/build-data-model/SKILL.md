---
name: build-data-model
description: "Analyze source schemas and propose a common data model based on industry standards. Presents the model for user confirmation before proceeding."
---

# Build Data Model

Analyze all configured data sources and propose a unified common data model, leveraging industry-standard schemas where applicable.

## When to Use This Skill

Use after `/configure-sources` has produced a `sources_manifest.json`. This skill reads the manifest, analyzes table schemas, identifies data domains, and proposes a star schema data model.

## MCP Tools Used

| Tool | Purpose |
|------|---------|
| `get_table_details` | Deep inspection of table schemas and statistics |
| `execute_sql` | Sample data, check relationships, validate join keys |

## Workflow

### Step 1: Load Sources Manifest

Read `sources_manifest.json` from the project root. This contains all selected sources with their table schemas.

### Step 2: Analyze Data Domains

Group tables into logical data domains by analyzing:

1. **Table names** - `customers`, `orders`, `products` -> Commerce domain
2. **Column patterns** - `patient_id`, `diagnosis_code` -> Healthcare domain
3. **Foreign key relationships** - Shared key columns across tables
4. **Data types and cardinality** - Identify dimensions vs. facts

Common domain groupings:

| Domain | Typical Tables | Key Columns |
|--------|---------------|-------------|
| **Customers** | customers, contacts, accounts | customer_id, email |
| **Orders/Transactions** | orders, order_items, invoices | order_id, customer_id, amount |
| **Products** | products, categories, inventory | product_id, sku, category |
| **Finance** | payments, refunds, ledger | transaction_id, amount, currency |
| **Employees/HR** | employees, departments, roles | employee_id, department_id |
| **Marketing** | campaigns, leads, interactions | campaign_id, channel |
| **Supply Chain** | suppliers, shipments, warehouses | supplier_id, shipment_id |

### Step 3: Map to Industry Standards

Reference [industry-standards.md](industry-standards.md) to align the model with recognized standards:

| Industry | Standard | Key Concepts |
|----------|----------|-------------|
| Retail/Commerce | NRF Data Model | Customer, Transaction, Item, Store, Promotion |
| Financial Services | FIBO | Legal Entity, Financial Instrument, Contract |
| Healthcare | HL7 FHIR / OMOP CDM | Patient, Encounter, Observation, Condition |
| Manufacturing | ISA-95 / B2MML | Product, Process, Resource, Schedule |
| General | Schema.org | Person, Organization, Event, Product |

### Step 4: Propose Common Data Model

Design a star schema (or snowflake schema for complex models):

#### Dimension Tables
- Apply Slowly Changing Dimension (SCD) Type 2 where history matters
- Standardize naming: `dim_<domain>` (e.g., `dim_customer`, `dim_product`)
- Include surrogate keys, natural keys, and audit columns

#### Fact Tables
- Standardize naming: `fact_<event>` (e.g., `fact_orders`, `fact_payments`)
- Include foreign keys to all relevant dimensions
- Include measures (amounts, quantities, counts)
- Include event timestamp and audit columns

#### Bridge Tables
- For many-to-many relationships: `bridge_<relationship>`

#### Standard Audit Columns (all tables)
```sql
_source_system    STRING    -- Origin system identifier
_source_table     STRING    -- Source table name
_loaded_at        TIMESTAMP -- When the record was loaded
_updated_at       TIMESTAMP -- When the record was last updated
_is_current       BOOLEAN   -- For SCD Type 2 dimensions
_valid_from       TIMESTAMP -- For SCD Type 2 dimensions
_valid_to         TIMESTAMP -- For SCD Type 2 dimensions
```

### Step 5: Present Model for Confirmation

Present the proposed model to the user in a clear format:

```
=== Proposed Common Data Model ===

Target catalog: unified_model
Target schema: gold

DIMENSIONS:
  dim_customer (SCD Type 2)
    - customer_key (BIGINT, surrogate)
    - customer_id (STRING, natural key, from: main.sales.customers, postgres_crm.public.clients)
    - customer_name (STRING)
    - email (STRING)
    - region (STRING)
    - segment (STRING)
    ...

  dim_product
    - product_key (BIGINT, surrogate)
    - product_id (STRING, natural key, from: main.sales.products)
    - product_name (STRING)
    - category (STRING)
    ...

FACTS:
  fact_orders (grain: one row per order line item)
    - order_key (BIGINT, surrogate)
    - customer_key (FK -> dim_customer)
    - product_key (FK -> dim_product)
    - order_date (DATE)
    - quantity (INT)
    - unit_price (DECIMAL)
    - total_amount (DECIMAL)
    ...

COLUMN MAPPINGS:
  dim_customer.customer_name:
    - main.sales.customers.name
    - postgres_crm.public.clients.full_name
    (COALESCE with priority: native > federated)

Do you want to proceed with this model? (yes/modify/cancel)
```

### Step 6: Save Approved Model

Write the approved model to `data_model.json`:

```json
{
  "version": 1,
  "target_catalog": "unified_model",
  "target_schema": "gold",
  "industry_standard": "NRF",
  "tables": [
    {
      "name": "dim_customer",
      "type": "dimension",
      "scd_type": 2,
      "columns": [...],
      "source_mappings": [...]
    }
  ]
}
```

Also generate DDL statements in `data_model.sql` for review.

## User Confirmation Checkpoint

**This skill MUST pause and ask the user to confirm the model before proceeding.**

Present:
1. Visual table of all proposed tables with column counts
2. Source-to-target column mappings
3. Identified industry standard alignment
4. Any ambiguities or conflicts that need resolution

Only proceed to `/deploy-pipelines` after explicit user approval.

## Reference Files

- [industry-standards.md](industry-standards.md) - Industry-standard data model references

## Common Issues

| Issue | Solution |
|-------|----------|
| **Conflicting column names across sources** | Propose aliases and ask user to confirm |
| **No clear primary key** | Suggest surrogate key generation |
| **Mixed data types for same concept** | Propose CAST/COALESCE with type standardization |
| **Too many tables** | Group into domains and let user select which to include |

## Related Skills

- [configure-sources](../configure-sources/SKILL.md) - Previous step
- [deploy-pipelines](../deploy-pipelines/SKILL.md) - Next step
