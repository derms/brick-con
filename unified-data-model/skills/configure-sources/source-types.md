# Supported Source Types

## Source Classification

### Native Unity Catalog
Tables managed directly by Databricks. Includes:
- Tables created via SQL/Spark
- Tables created by Spark Declarative Pipelines (DLT)
- External tables pointing to cloud storage
- Tables ingested via Lakeflow Connect

### Delta Sharing Recipients
Tables shared from other Databricks workspaces or Delta Sharing-compatible platforms. These appear as regular catalogs after recipient configuration.

### Foreign Catalogs (Query Federation)
Tables in external databases accessed via Lakehouse Federation. Supported databases:

| Database | Connection Type | Default Port | Notes |
|----------|----------------|-------------|-------|
| PostgreSQL | `POSTGRESQL` | 5432 | Full pushdown support |
| MySQL | `MYSQL` | 3306 | Full pushdown support |
| SQL Server | `SQLSERVER` | 1433 | Full pushdown support |
| Snowflake | `SNOWFLAKE` | 443 | Requires warehouse name |
| BigQuery | `BIGQUERY` | N/A | Uses service account JSON |
| Redshift | `REDSHIFT` | 5439 | Full pushdown support |

### Connection Option Templates

#### PostgreSQL
```json
{
  "host": "db.example.com",
  "port": "5432",
  "user": "readonly_user",
  "password": "***",
  "database": "production"
}
```

#### MySQL
```json
{
  "host": "mysql.example.com",
  "port": "3306",
  "user": "reader",
  "password": "***",
  "database": "app_db"
}
```

#### SQL Server
```json
{
  "host": "sqlserver.example.com",
  "port": "1433",
  "user": "reader",
  "password": "***",
  "database": "analytics"
}
```

#### Snowflake
```json
{
  "host": "account.snowflakecomputing.com",
  "user": "reader",
  "password": "***",
  "sfWarehouse": "COMPUTE_WH"
}
```

#### BigQuery
```json
{
  "GoogleServiceAccountKeyJson": "{...service account key JSON...}",
  "ProjectId": "my-gcp-project"
}
```

#### Redshift
```json
{
  "host": "cluster.region.redshift.amazonaws.com",
  "port": "5439",
  "user": "reader",
  "password": "***",
  "database": "analytics"
}
```
