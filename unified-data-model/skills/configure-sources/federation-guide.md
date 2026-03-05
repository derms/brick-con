# Query Federation Guide

Lakehouse Federation enables querying external databases directly from Databricks without moving data.

## Supported Sources

| Source | Connection Type | Required Options |
|--------|----------------|-----------------|
| PostgreSQL | `POSTGRESQL` | host, port, user, password, database |
| MySQL | `MYSQL` | host, port, user, password, database |
| SQL Server | `SQLSERVER` | host, port, user, password, database |
| Snowflake | `SNOWFLAKE` | host, user, password, warehouse, sfWarehouse |
| BigQuery | `BIGQUERY` | GoogleServiceAccountKeyJson, ProjectId |
| Redshift | `REDSHIFT` | host, port, user, password, database |

## Connection Setup Pattern

### 1. Create Connection

```python
manage_uc_connections(
    action="create",
    name="<connection_name>",
    connection_type="<TYPE>",
    options={
        "host": "<hostname>",
        "port": "<port>",
        "user": "<username>",
        "password": "<password>",
        "database": "<database>"
    },
    comment="Description of this connection"
)
```

### 2. Create Foreign Catalog

```python
manage_uc_connections(
    action="create_foreign_catalog",
    connection_name="<connection_name>",
    catalog_name="<catalog_name>",
    catalog_options={"database": "<database>"},
    warehouse_id="<warehouse_id>"
)
```

### 3. Query Foreign Tables

```sql
SELECT * FROM <catalog_name>.<schema>.<table> LIMIT 10
```

## Delta Sharing

Delta Sharing enables secure, cross-organization data sharing.

### List Available Shares

```python
manage_uc_sharing(action="list_shares")
```

### List Share Recipients

```python
manage_uc_sharing(action="list_recipients")
```

### Shared catalogs appear as regular catalogs

Once a delta sharing recipient is configured, the shared catalog appears in `SHOW CATALOGS` and can be queried like any other catalog.

## Lakeflow Connect

Lakeflow Connect provides managed ingestion connectors for SaaS applications.

### Supported Connectors

- Salesforce
- SAP
- Google Analytics
- Workday
- ServiceNow
- HubSpot
- Netsuite
- And more

### How It Works

1. Lakeflow Connect pipelines ingest data into Unity Catalog tables
2. These tables appear as regular managed tables in Unity Catalog
3. They are automatically discovered during source configuration
4. Look for tables with names matching connector patterns (e.g., `salesforce_*`, `sap_*`)

### Identifying Lakeflow Connect Tables

```sql
-- Find tables created by ingestion pipelines
SELECT t.table_catalog, t.table_schema, t.table_name, t.comment
FROM system.information_schema.tables t
WHERE t.table_schema LIKE '%_ingestion%'
   OR t.comment LIKE '%lakeflow%'
   OR t.comment LIKE '%ingestion%'
ORDER BY t.table_catalog, t.table_schema, t.table_name
```

## Performance Considerations

| Source Type | Query Performance | Best For |
|-------------|------------------|----------|
| Native UC | Fastest | Primary data, frequent queries |
| Delta Sharing | Fast (reads Delta directly) | Cross-org sharing, large datasets |
| Lakeflow Connect | Fast (data is local) | SaaS ingestion, incremental sync |
| Query Federation | Slower (pushdown limited) | Ad-hoc queries, small-medium tables |

### Federation Best Practices

- Use federation for schema discovery and prototyping
- For production workloads, materialize federated data into Delta tables via pipelines
- Leverage query pushdown: simple filters push down, complex joins may not
- Set appropriate timeouts for slow external sources
