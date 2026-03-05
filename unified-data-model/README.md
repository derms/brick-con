# Unified Data Model Plugin

End-to-end multi-source data integration on Databricks. Connects disparate data sources, builds a common data model, deploys pipelines, creates analytics, and generates insights.

## Prerequisites

- [Databricks AI Dev Kit](https://github.com/databricks-solutions/ai-dev-kit) installed
- Databricks CLI v0.229.0+ authenticated
- Node.js 18+ and uv (for the insights app)

## Skills

| Skill | Command | Description |
|-------|---------|-------------|
| Connect Workspace | `/connect-workspace` | Authenticate and select SQL warehouse |
| Configure Sources | `/configure-sources` | Discover and connect data sources (UC, federation, delta sharing, Lakeflow Connect) |
| Build Data Model | `/build-data-model` | Analyze schemas and propose a common data model based on industry standards |
| Deploy Pipelines | `/deploy-pipelines` | Generate and deploy SDP/DLT pipelines (bronze/silver/gold) |
| Create Analytics | `/create-analytics` | Create AI/BI dashboard and Genie Space |
| Generate Insights App | `/generate-insights-app` | Run Genie deep research and deploy an Apeiron-style insights app |

## Orchestrator Command

Run `/unified-model` to execute all 6 phases sequentially with confirmation checkpoints.

## Data Source Types

- **Unity Catalog** - Existing catalogs/schemas (including delta sharing recipients)
- **Query Federation** - PostgreSQL, MySQL, SQL Server, Snowflake, BigQuery, Redshift via foreign connections
- **Delta Sharing** - Cross-organization data sharing
- **Lakeflow Connect** - Managed ingestion connectors (Salesforce, SAP, etc.)
