<p align="center">
  <img src="docs/images/hero-banner.svg" alt="unified-data-model: Multi-source data unification on Databricks" width="100%"/>
</p>

<p align="center">
  <strong>From scattered data to unified insights -- in one session.</strong>
</p>

<p align="center">
  <a href="#quick-start"><img src="https://img.shields.io/badge/Quick_Start-blue?style=for-the-badge" alt="Quick Start"/></a>
  <a href="#the-demo"><img src="https://img.shields.io/badge/Zero_to_Hero_Demo-purple?style=for-the-badge" alt="Demo"/></a>
  <a href="https://github.com/databricks-solutions/ai-dev-kit"><img src="https://img.shields.io/badge/AI_Dev_Kit-orange?style=for-the-badge&logo=databricks&logoColor=white" alt="AI Dev Kit"/></a>
</p>

---

## What is this?

This is our entry for **brick-con**, an internal Databricks competition. It contains:

- **`unified-data-model/`** -- a Claude Code plugin that unifies multi-source data into a governed model on Databricks
- **`zero-to-hero/`** -- a complete end-to-end demo showcasing a post-acquisition data unification scenario

### The Plugin: unified-data-model

**unified-data-model** is a Claude Code plugin that handles the hard parts of multi-source data unification:

- **Schema conflicts** -- different column names, data types, and ID formats across systems
- **Currency conversion** -- multi-currency orders normalized to a single base
- **Customer deduplication** -- matching records across systems by email, phone, or fuzzy name matching
- **Industry-standard modeling** -- automatically aligns to NRF, FIBO, HL7, or ISA-95 standards
- **End-to-end automation** -- from connection setup to a deployed insights app

It leverages the [Databricks AI Dev Kit](https://github.com/databricks-solutions/ai-dev-kit) MCP server for all Databricks operations.

---

## The Problem

Your company just acquired another company. Same business domain. Completely different data models.

<p align="center">
  <img src="docs/images/schema-conflict.svg" alt="Schema conflict between Meridian Commerce and Apex Retail" width="100%"/>
</p>

Customers are `customers` in one system and `clients` in the other. Regions are `"Northeast"` vs `"NE"`. Orders are in USD vs multi-currency. Status codes are `"completed"` vs `"FULFILLED"`. And ~15% of customers exist in both systems.

**brick-con solves this in 6 phases.**

---

## How It Works

<p align="center">
  <img src="docs/images/phase-flow.svg" alt="6-phase workflow" width="100%"/>
</p>

| Phase | Skill | What Happens |
|:-----:|-------|-------------|
| **1** | `/connect-workspace` | Authenticate with Databricks, select a SQL warehouse |
| **2** | `/configure-sources` | Discover catalogs, create federation connections, introspect schemas |
| **3** | `/build-data-model` | AI proposes a star schema aligned to industry standards -- **you confirm** |
| **4** | `/deploy-pipelines` | Generates bronze/silver/gold SDP pipelines, deploys via Asset Bundles |
| **5** | `/create-analytics` | Creates AI/BI dashboard + Genie Space for natural language queries |
| **6** | `/generate-insights-app` | Genie deep research (10 insights) + deploys a stylish web app |

Or run `/unified-model` to execute all 6 phases with confirmation checkpoints.

---

## The Result

<p align="center">
  <img src="docs/images/app-preview.svg" alt="Apeiron-style insights app" width="100%"/>
</p>

A production-ready insights app with:
- Combined KPIs across both entities
- 10 deep research insights powered by Genie
- Cost reduction and revenue growth opportunities
- Dark-themed, card-based design inspired by [apeiron.vc](https://apeiron.vc/fund-of-funds/)

---

## Quick Start

### Prerequisites

- Databricks workspace with Unity Catalog
- [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/) v0.229.0+
- [AI Dev Kit](https://github.com/databricks-solutions/ai-dev-kit) installed
- Node.js 18+ and [uv](https://github.com/astral-sh/uv) for the insights app

### Install

```bash
# Clone the repo
git clone https://github.com/dermot-smyth_data/brick-con.git
cd brick-con

# Install AI Dev Kit (if not already installed)
bash <(curl -sL https://raw.githubusercontent.com/databricks-solutions/ai-dev-kit/main/install.sh)

# Run the full workflow
/unified-model
```

### Or run individual phases

```bash
/connect-workspace        # Phase 1
/configure-sources        # Phase 2
/build-data-model         # Phase 3 (requires confirmation)
/deploy-pipelines         # Phase 4
/create-analytics         # Phase 5
/generate-insights-app    # Phase 6
```

---

## The Demo: zero-to-hero

The [`zero-to-hero/`](zero-to-hero/) directory contains a complete end-to-end demo with a realistic post-acquisition scenario.

### Scenario

**Meridian Commerce** (your company, data in Databricks Lakebase) acquires **Apex Retail** (data in Snowflake). Same retail domain, completely incompatible schemas:

| Concept | Meridian (Lakebase) | Apex (Snowflake) |
|---------|-------------------|-----------------|
| Customer ID | `customer_id` INT `42` | `client_code` VARCHAR `APX-C-0042` |
| Customer Name | `first_name` + `last_name` | `full_name` |
| Email | `email` | `contact_email` |
| Region | `"Northeast"` | `"NE"` |
| Product ID | `product_id` INT `7` | `sku` VARCHAR `APX-SKU-0007` |
| Category | `category` = `"Electronics"` | `department` = `"Technology"` |
| Order Amount | `total_amount` (USD) | `order_total` + `currency` + `exchange_rate_usd` |
| Order Status | `"completed"` | `"FULFILLED"` |

### Run the Demo

```bash
cd zero-to-hero

# Step 1: Generate Meridian data in Lakebase (500 customers, 100 products, 2000 orders)
python3 scripts/generate_meridian_data.py --profile YOUR_PROFILE

# Step 2: Generate Apex data
# Option A: In Snowflake (run scripts/generate_apex_snowflake.sql)
# Option B: Self-contained in Databricks (no Snowflake needed):
python3 scripts/generate_apex_databricks.py --profile YOUR_PROFILE

# Step 3: Run the plugin
/unified-model
```

The scripts generate ~15% customer overlap (matched by email) to demonstrate cross-system deduplication.

---

## Supported Data Sources

| Source Type | Integration | Used In Phase |
|------------|-------------|:------------:|
| **Unity Catalog** (native tables) | Direct reference | 2 |
| **Lakebase** | Native tables | 2 |
| **Query Federation** | `CREATE CONNECTION` + `CREATE FOREIGN CATALOG` | 2 |
| **Delta Sharing** | Shared catalogs appear as native | 2 |
| **Lakeflow Connect** | Managed ingestion (Salesforce, SAP, etc.) | 2 |

Supported federation targets: PostgreSQL, MySQL, SQL Server, Snowflake, BigQuery, Redshift.

---

## Plugin Architecture (`unified-data-model/`)

```
unified-data-model/
├── .claude-plugin/plugin.json       # Plugin manifest
├── .mcp.json                        # AI Dev Kit MCP server dependency
├── skills/
│   ├── connect-workspace/           # Phase 1: Auth + warehouse
│   ├── configure-sources/           # Phase 2: Multi-source discovery
│   │   ├── federation-guide.md      #   Query federation reference
│   │   └── source-types.md          #   Connection templates
│   ├── build-data-model/            # Phase 3: AI-proposed model
│   │   └── industry-standards.md    #   NRF, FIBO, HL7, ISA-95
│   ├── deploy-pipelines/            # Phase 4: SDP generation
│   ├── create-analytics/            # Phase 5: Dashboard + Genie
│   └── generate-insights-app/       # Phase 6: Research + app
│       └── app-template/            #   React + FastAPI + Tailwind
├── commands/
│   └── unified-model.md             # /unified-model orchestrator
└── agents/
    └── data-model-architect.md      # Schema analysis sub-agent
```

### AI Dev Kit MCP Tools Used

| Tool | Phase | Purpose |
|------|:-----:|---------|
| `list_warehouses` / `get_best_warehouse` | 1 | Select compute |
| `manage_uc_objects` | 2 | List catalogs, schemas, tables |
| `manage_uc_connections` | 2 | Create federation connections + foreign catalogs |
| `manage_uc_sharing` | 2 | List delta sharing providers |
| `execute_sql` | 2-5 | Schema introspection, DDL, validation |
| `get_table_details` | 2-3 | Column stats and profiling |
| `create_or_update_dashboard` | 5 | Deploy AI/BI dashboard |
| `publish_dashboard` | 5 | Publish for sharing |
| `create_or_update_genie` | 5 | Create Genie Space |
| `ask_genie` | 6 | Deep research queries |

---

## Key Design Decisions

**Plugin, not a skill** -- The scope requires 6 independent skills, a sub-agent, an orchestrator command, and an app template. A single skill would be too monolithic.

**AI Dev Kit as runtime dependency** -- All Databricks operations go through the MCP server. The plugin provides guidance and orchestration; the MCP server provides execution.

**User confirmation at Phase 3** -- The data model is never deployed without explicit approval. The AI proposes; the human decides.

**Industry standards as guidance** -- The model builder references NRF, FIBO, HL7, ISA-95, and Schema.org but adapts to actual data shapes rather than forcing rigid templates.

**Pre-built app template** -- The Apeiron-style frontend is a complete React app. Phase 6 injects insight data and deploys -- no frontend development required.

---

## Contributing

1. Fork the repo
2. Create a feature branch
3. Add your changes
4. Submit a PR

---

<p align="center">
  <sub>Built for <strong>brick-con</strong> with <a href="https://github.com/databricks-solutions/ai-dev-kit">Databricks AI Dev Kit</a> and <a href="https://claude.ai/claude-code">Claude Code</a></sub>
</p>
