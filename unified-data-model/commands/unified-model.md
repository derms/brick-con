---
name: unified-model
description: "End-to-end unified data model workflow: connect, configure sources, build model, deploy pipelines, create analytics, and generate insights app."
---

# Unified Data Model - Full Workflow

Execute all 6 phases of the unified data model workflow sequentially, with user confirmation checkpoints between each phase.

## Phase Overview

```
Phase 1: Connect Workspace     -> Authenticate + select warehouse
Phase 2: Configure Sources      -> Discover + select data sources
Phase 3: Build Data Model       -> Propose common model (USER CONFIRMATION REQUIRED)
Phase 4: Deploy Pipelines       -> Generate + deploy SDP pipelines
Phase 5: Create Analytics       -> Dashboard + Genie Space
Phase 6: Generate Insights App  -> Genie deep research + Apeiron-style app
```

## Execution Instructions

### Phase 1: Connect Workspace
Invoke the `connect-workspace` skill.
- Authenticate with Databricks CLI
- Select a SQL warehouse
- Save context to `.unified-model-context.json`
- **Checkpoint**: Confirm workspace connection before proceeding

### Phase 2: Configure Sources
Invoke the `configure-sources` skill.
- List all available catalogs (native, federated, shared)
- Present source selection menu to user
- For new federated sources, collect connection details
- Introspect selected schemas
- Save to `sources_manifest.json`
- **Checkpoint**: Confirm selected sources before proceeding

### Phase 3: Build Data Model
Invoke the `build-data-model` skill. Use the `data-model-architect` agent for schema analysis.
- Analyze all source schemas from manifest
- Identify data domains
- Map to industry standards
- Propose star schema with dimensions and facts
- **MANDATORY CHECKPOINT**: Present the proposed model and WAIT for user confirmation
- Save approved model to `data_model.json` and `data_model.sql`

### Phase 4: Deploy Pipelines
Invoke the `deploy-pipelines` skill.
- Create target catalog and schemas (bronze/silver/gold)
- Initialize pipeline project with `databricks pipelines init`
- Generate bronze, silver, and gold layer transformations
- Deploy via Databricks Asset Bundles
- Run the pipeline and wait for completion
- Validate row counts
- **Checkpoint**: Confirm pipeline success before proceeding

### Phase 5: Create Analytics
Invoke the `create-analytics` skill.
- Design dashboard queries against gold layer
- Test ALL queries via `execute_sql` before deploying
- Create and publish AI/BI dashboard
- Create Genie Space with gold layer tables and sample questions
- Test the Genie Space with a sample question
- **Checkpoint**: Confirm dashboard and Genie Space are working

### Phase 6: Generate Insights App
Invoke the `generate-insights-app` skill.
- Run 10 Genie deep research questions:
  1. Cost reduction opportunities (REQUIRED)
  2. Revenue & profit growth (REQUIRED)
  3. Customer segmentation
  4. Top performers
  5. Seasonal patterns
  6. Anomalies & outliers
  7. Geographic distribution
  8. Customer retention
  9. Operational efficiency
  10. Growth forecast
- Structure responses into `insights.json`
- Copy app template, inject insights data
- Build React frontend
- Deploy as Databricks App
- **Final output**: App URL for the insights dashboard

## Error Handling

If any phase fails:
1. Report the error clearly
2. Suggest remediation steps
3. Ask user if they want to retry the phase or skip to the next
4. Never proceed past Phase 3 without user confirmation of the data model
