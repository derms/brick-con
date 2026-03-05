---
name: deploy-pipelines
description: "Generate and deploy Spark Declarative Pipelines (SDP/DLT) implementing the approved common data model with bronze/silver/gold medallion architecture."
---

# Deploy Pipelines

Generate and deploy Spark Declarative Pipelines that materialize the approved common data model using the bronze/silver/gold medallion architecture.

## When to Use This Skill

Use after `/build-data-model` has produced an approved `data_model.json`. This skill generates pipeline code and deploys it to Databricks.

## MCP Tools Used

| Tool | Purpose |
|------|---------|
| `execute_sql` | Create target catalog/schema, run DDL |
| `manage_uc_objects` | Create catalog and schema if needed |

## Referenced Skills

This skill follows patterns from the ai-dev-kit `databricks-spark-declarative-pipelines` skill. Use Databricks Asset Bundles for production-ready deployment.

## Workflow

### Step 1: Create Target Catalog and Schema

```python
execute_sql("CREATE CATALOG IF NOT EXISTS unified_model")
execute_sql("CREATE SCHEMA IF NOT EXISTS unified_model.bronze")
execute_sql("CREATE SCHEMA IF NOT EXISTS unified_model.silver")
execute_sql("CREATE SCHEMA IF NOT EXISTS unified_model.gold")
```

### Step 2: Initialize Pipeline Project

```bash
databricks pipelines init
```

When prompted:
- **Project name**: `unified_model_pipeline`
- **Catalog**: `unified_model`
- **Language**: SQL (default) or Python based on user preference

### Step 3: Generate Bronze Layer

For each source table in `sources_manifest.json`, create a bronze materialized view or streaming table.

#### Native Unity Catalog Sources (direct reference)
```sql
-- Bronze: Direct reference to source (no data movement needed)
CREATE OR REFRESH MATERIALIZED VIEW unified_model.bronze.brz_<source>_<table>
AS SELECT *, current_timestamp() AS _loaded_at, '<source>' AS _source_system
FROM <catalog>.<schema>.<table>;
```

#### Federated Sources (materialize for performance)
```sql
-- Bronze: Materialize federated data into Delta
CREATE OR REFRESH MATERIALIZED VIEW unified_model.bronze.brz_<source>_<table>
AS SELECT *, current_timestamp() AS _loaded_at, '<source>' AS _source_system
FROM <foreign_catalog>.<schema>.<table>;
```

#### Delta Sharing Sources
```sql
-- Bronze: Reference shared data
CREATE OR REFRESH MATERIALIZED VIEW unified_model.bronze.brz_<source>_<table>
AS SELECT *, current_timestamp() AS _loaded_at, 'delta_sharing' AS _source_system
FROM <shared_catalog>.<schema>.<table>;
```

### Step 4: Generate Silver Layer

Clean, conform, and deduplicate data:

```sql
-- Silver: Cleaned and conformed
CREATE OR REFRESH MATERIALIZED VIEW unified_model.silver.slv_<entity>
(
  CONSTRAINT valid_pk EXPECT (<pk_column> IS NOT NULL) ON VIOLATION DROP ROW,
  CONSTRAINT valid_dates EXPECT (<date_col> <= current_date()) ON VIOLATION DROP ROW
)
AS SELECT
    <standardized_columns>,
    current_timestamp() AS _updated_at
FROM unified_model.bronze.brz_<source>_<table>
WHERE <dedup_logic>;
```

#### Cross-Source Unification (Silver)

When multiple sources contribute to the same entity:

```sql
-- Silver: Unified customer from multiple sources
CREATE OR REFRESH MATERIALIZED VIEW unified_model.silver.slv_customer
AS
SELECT
    COALESCE(a.customer_id, b.client_id) AS customer_id,
    COALESCE(a.name, b.full_name) AS customer_name,
    COALESCE(a.email, b.email_address) AS email,
    COALESCE(a.region, b.territory) AS region,
    CASE
        WHEN a.customer_id IS NOT NULL AND b.client_id IS NOT NULL THEN 'both'
        WHEN a.customer_id IS NOT NULL THEN 'native'
        ELSE 'federated'
    END AS _source_system,
    current_timestamp() AS _updated_at
FROM unified_model.bronze.brz_main_customers a
FULL OUTER JOIN unified_model.bronze.brz_postgres_clients b
    ON a.email = b.email_address;
```

### Step 5: Generate Gold Layer

Create the star schema tables from the approved data model:

#### Dimensions
```sql
-- Gold: Customer dimension (SCD Type 2 handled by DLT)
CREATE OR REFRESH MATERIALIZED VIEW unified_model.gold.dim_customer
AS SELECT
    ROW_NUMBER() OVER (ORDER BY customer_id) AS customer_key,
    customer_id,
    customer_name,
    email,
    region,
    segment,
    _source_system,
    current_timestamp() AS _loaded_at,
    TRUE AS _is_current
FROM unified_model.silver.slv_customer;
```

#### Facts
```sql
-- Gold: Orders fact table
CREATE OR REFRESH MATERIALIZED VIEW unified_model.gold.fact_orders
AS SELECT
    ROW_NUMBER() OVER (ORDER BY o.order_id) AS order_key,
    dc.customer_key,
    dp.product_key,
    dd.date_key,
    o.order_id,
    o.order_date,
    o.quantity,
    o.unit_price,
    o.total_amount,
    o._source_system,
    current_timestamp() AS _loaded_at
FROM unified_model.silver.slv_orders o
JOIN unified_model.gold.dim_customer dc ON o.customer_id = dc.customer_id
JOIN unified_model.gold.dim_product dp ON o.product_id = dp.product_id
LEFT JOIN unified_model.gold.dim_date dd ON o.order_date = dd.calendar_date;
```

#### Date Dimension (standard)
```sql
-- Gold: Date dimension (generated)
CREATE OR REFRESH MATERIALIZED VIEW unified_model.gold.dim_date
AS
WITH dates AS (
    SELECT explode(sequence(
        DATE '2020-01-01',
        DATE '2030-12-31',
        INTERVAL 1 DAY
    )) AS calendar_date
)
SELECT
    CAST(date_format(calendar_date, 'yyyyMMdd') AS INT) AS date_key,
    calendar_date,
    year(calendar_date) AS year,
    quarter(calendar_date) AS quarter,
    month(calendar_date) AS month,
    day(calendar_date) AS day_of_month,
    dayofweek(calendar_date) AS day_of_week,
    date_format(calendar_date, 'EEEE') AS day_name,
    date_format(calendar_date, 'MMMM') AS month_name,
    weekofyear(calendar_date) AS week_of_year,
    CASE WHEN dayofweek(calendar_date) IN (1, 7) THEN TRUE ELSE FALSE END AS is_weekend
FROM dates;
```

### Step 6: Create Pipeline Bundle Configuration

Generate `databricks.yml`:

```yaml
bundle:
  name: unified_model_pipeline

resources:
  pipelines:
    unified_model_etl:
      name: "Unified Data Model ETL"
      target: "unified_model"
      catalog: "unified_model"
      libraries:
        - notebook:
            path: ./src/transformations/bronze.sql
        - notebook:
            path: ./src/transformations/silver.sql
        - notebook:
            path: ./src/transformations/gold.sql
      configuration:
        pipelines.channel: "PREVIEW"
      serverless: true
      continuous: false

targets:
  dev:
    mode: development
    default: true
  prod:
    mode: production
```

### Step 7: Deploy and Run

```bash
# Validate the bundle
databricks bundle validate

# Deploy
databricks bundle deploy --target dev

# Run the pipeline
databricks bundle run unified_model_etl --target dev
```

Monitor the pipeline run:
```bash
databricks pipelines get <pipeline_id> --profile <profile>
```

### Step 8: Validate Results

```python
# Check row counts in gold tables
execute_sql("""
    SELECT 'dim_customer' AS table_name, COUNT(*) AS row_count FROM unified_model.gold.dim_customer
    UNION ALL
    SELECT 'dim_product', COUNT(*) FROM unified_model.gold.dim_product
    UNION ALL
    SELECT 'fact_orders', COUNT(*) FROM unified_model.gold.fact_orders
""")
```

## Common Issues

| Issue | Solution |
|-------|----------|
| **Catalog creation permission denied** | Need CREATE CATALOG privilege on the metastore |
| **Pipeline fails on federated source** | Check that the SQL warehouse can reach the external database |
| **Duplicate keys in dimensions** | Add deduplication logic in the silver layer |
| **Pipeline timeout** | Increase pipeline timeout or reduce initial data scope |
| **Schema evolution** | SDP handles schema evolution automatically for streaming tables |

## Related Skills

- [build-data-model](../build-data-model/SKILL.md) - Previous step
- [create-analytics](../create-analytics/SKILL.md) - Next step
