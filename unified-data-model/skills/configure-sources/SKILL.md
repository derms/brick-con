---
name: configure-sources
description: "Discover and configure data sources: Unity Catalog, query federation, delta sharing, and Lakeflow Connect. Produces a sources manifest for data modeling."
---

# Configure Sources

Discover, connect, and select data sources from multiple integration types. Produces a `sources_manifest.json` that downstream skills use for data modeling and pipeline generation.

## When to Use This Skill

Use after `/connect-workspace` to identify which data sources should be included in the unified data model.

## MCP Tools Used

| Tool | Purpose |
|------|---------|
| `execute_sql` | Schema introspection (SHOW CATALOGS, INFORMATION_SCHEMA) |
| `manage_uc_objects` | List catalogs, schemas, tables |
| `manage_uc_connections` | Create/list foreign connections for query federation |
| `manage_uc_sharing` | List delta sharing providers and shares |
| `get_table_details` | Inspect table schemas, row counts, column stats |

## Workflow

### Step 1: Discover Existing Sources

List all available catalogs and classify them:

```python
# List all catalogs
manage_uc_objects(action="list", object_type="catalog")
```

```sql
-- Classify catalogs by type
SELECT catalog_name, catalog_type, comment
FROM system.information_schema.catalogs
ORDER BY catalog_name
```

Catalog types:
- `MANAGED_CATALOG` - Native Unity Catalog (including delta sharing recipients)
- `FOREIGN_CATALOG` - Query federation (Lakehouse Federation)
- `SYSTEM` - System catalog

### Step 2: Present Source Selection Menu

Present the user with a categorized list:

```
=== Available Data Sources ===

UNITY CATALOG (native):
  1. [x] main (default catalog)
  2. [ ] analytics_prod
  3. [ ] shared_partner_data (delta sharing)

FEDERATED (foreign connections):
  4. [ ] snowflake_warehouse (Snowflake)
  5. [ ] postgres_crm (PostgreSQL)

LAKEFLOW CONNECT (managed ingestion):
  6. [ ] salesforce_connector

NEW CONNECTION:
  7. [ ] Add new federated source...

Select sources (comma-separated numbers): _
```

### Step 3: Add New Federated Sources (if selected)

For new query federation connections:

```python
# Create the connection
manage_uc_connections(
    action="create",
    name="my_postgres",
    connection_type="POSTGRESQL",
    options={
        "host": "db.example.com",
        "port": "5432",
        "user": "reader",
        "password": "***",
        "database": "production"
    },
    comment="Production PostgreSQL CRM database"
)

# Create foreign catalog
manage_uc_connections(
    action="create_foreign_catalog",
    connection_name="my_postgres",
    catalog_name="postgres_crm",
    catalog_options={"database": "production"},
    warehouse_id="<warehouse_id>"
)
```

Supported connection types:
- `POSTGRESQL` - PostgreSQL
- `MYSQL` - MySQL
- `SQLSERVER` - SQL Server
- `SNOWFLAKE` - Snowflake
- `BIGQUERY` - Google BigQuery
- `REDSHIFT` - Amazon Redshift

### Step 4: Select Schemas Within Chosen Catalogs

For each selected catalog, list and select schemas:

```python
manage_uc_objects(action="list", object_type="schema", catalog_name="my_catalog")
```

### Step 5: Introspect Selected Schemas

For each selected schema, get full table details:

```python
get_table_details(
    catalog="my_catalog",
    schema="my_schema",
    table_stat_level="SIMPLE"
)
```

Also gather column-level detail:

```sql
SELECT table_name, column_name, data_type, is_nullable, comment
FROM my_catalog.information_schema.columns
WHERE table_schema = 'my_schema'
ORDER BY table_name, ordinal_position
```

### Step 6: Generate Sources Manifest

Write `sources_manifest.json`:

```json
{
  "version": 1,
  "created_at": "2026-03-05T10:00:00Z",
  "sources": [
    {
      "catalog": "main",
      "schema": "sales",
      "type": "native",
      "tables": [
        {
          "name": "customers",
          "row_count": 50000,
          "columns": [
            {"name": "customer_id", "type": "BIGINT", "nullable": false},
            {"name": "name", "type": "STRING", "nullable": false},
            {"name": "email", "type": "STRING", "nullable": true},
            {"name": "region", "type": "STRING", "nullable": true},
            {"name": "created_at", "type": "TIMESTAMP", "nullable": false}
          ]
        }
      ]
    },
    {
      "catalog": "postgres_crm",
      "schema": "public",
      "type": "federated",
      "connection": "my_postgres",
      "connection_type": "POSTGRESQL",
      "tables": []
    }
  ]
}
```

## Reference Files

- [federation-guide.md](federation-guide.md) - Detailed query federation setup
- [source-types.md](source-types.md) - Supported source types and connection options

## Prerequisites

- `/connect-workspace` completed (`.unified-model-context.json` exists)
- Appropriate permissions to list catalogs and create connections

## Common Issues

| Issue | Solution |
|-------|----------|
| **Cannot see shared catalogs** | Ensure delta sharing recipient is configured |
| **Foreign catalog creation fails** | Check connection credentials and network access |
| **INFORMATION_SCHEMA access denied** | Need USE CATALOG and USE SCHEMA grants |
| **Lakeflow Connect pipelines not visible** | Check that ingestion pipelines have completed initial sync |

## Related Skills

- [connect-workspace](../connect-workspace/SKILL.md) - Previous step
- [build-data-model](../build-data-model/SKILL.md) - Next step: analyze schemas and propose common model
