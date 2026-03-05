---
name: create-analytics
description: "Create an AI/BI dashboard and Genie Space for the unified data model gold layer tables."
---

# Create Analytics

Create an AI/BI dashboard and Genie Space on top of the unified data model's gold layer tables.

## When to Use This Skill

Use after `/deploy-pipelines` has successfully created and populated the gold layer tables.

## MCP Tools Used

| Tool | Purpose |
|------|---------|
| `get_table_details` | Inspect gold layer table schemas |
| `execute_sql` | Test dashboard queries before deployment |
| `create_or_update_dashboard` | Deploy AI/BI dashboard |
| `publish_dashboard` | Publish the dashboard for sharing |
| `create_or_update_genie` | Create Genie Space for natural language exploration |
| `ask_genie` | Test the Genie Space |

## Referenced Skills

- `databricks-aibi-dashboards` - Dashboard JSON schema and best practices
- `databricks-genie` - Genie Space creation and conversation API

## Workflow

### Step 1: Inspect Gold Layer Tables

```python
get_table_details(
    catalog="unified_model",
    schema="gold",
    table_stat_level="SIMPLE"
)
```

### Step 2: Design Dashboard Queries

Design SQL queries for each dashboard widget. Follow the **MANDATORY VALIDATION WORKFLOW** from the `databricks-aibi-dashboards` skill.

#### Typical Dashboard Pages

**Page 1: Executive Overview**
- KPI counters: Total customers, total revenue, total orders, avg order value
- Revenue trend line (monthly)
- Top 10 customers bar chart
- Revenue by region pie chart

**Page 2: Customer Analytics**
- Customer growth over time
- Customer segments breakdown
- Customer lifetime value distribution
- New vs returning customers

**Page 3: Product Analytics**
- Top products by revenue
- Category performance
- Product mix over time
- Inventory levels (if available)

**Page 4: Operational Metrics**
- Orders per day trend
- Average fulfillment time
- Source system distribution
- Data freshness indicators

### Step 3: Test ALL Queries

**CRITICAL: Test every query before deploying.**

```python
# Test each query
execute_sql("""
    SELECT
        COUNT(DISTINCT customer_key) AS total_customers,
        SUM(total_amount) AS total_revenue,
        COUNT(*) AS total_orders,
        AVG(total_amount) AS avg_order_value
    FROM unified_model.gold.fact_orders f
    JOIN unified_model.gold.dim_customer c ON f.customer_key = c.customer_key
""")
```

Fix any failing queries before proceeding.

### Step 4: Build and Deploy Dashboard

```python
create_or_update_dashboard(
    display_name="Unified Data Model - Analytics",
    warehouse_id="<warehouse_id>",
    serialized_dashboard="<dashboard_json>",
    parent_path="/Users/<user_email>"
)
```

### Step 5: Publish Dashboard

```python
publish_dashboard(
    dashboard_id="<dashboard_id>",
    publish=True
)
```

### Step 6: Create Genie Space

Inspect the gold layer tables to write good sample questions:

```python
create_or_update_genie(
    display_name="Unified Data Model Explorer",
    table_identifiers=[
        "unified_model.gold.dim_customer",
        "unified_model.gold.dim_product",
        "unified_model.gold.dim_date",
        "unified_model.gold.fact_orders"
    ],
    description="""Explore the unified data model combining data from multiple sources.

Tables:
- dim_customer: Customer demographics, segments, regions (SCD Type 2)
- dim_product: Product catalog with categories and pricing
- dim_date: Calendar dimension with year/quarter/month/week
- fact_orders: Order transactions with amounts, quantities, dates

Join fact_orders to dimensions using customer_key, product_key, and date_key.
Data sources include native Databricks tables, federated databases, and shared datasets.""",
    sample_questions=[
        "What were total sales last month?",
        "Who are our top 10 customers by revenue?",
        "How has monthly revenue trended over the past year?",
        "Which product categories generate the most revenue?",
        "What is the average order value by customer segment?",
        "Show me revenue by region for this quarter",
        "Which customers have the highest order frequency?",
        "What percentage of revenue comes from each data source?",
        "How many new customers did we acquire each month?",
        "What is our revenue growth rate quarter over quarter?"
    ]
)
```

### Step 7: Test Genie Space

```python
ask_genie(
    space_id="<space_id>",
    question="What were total sales last month?"
)
```

Verify the response is accurate and the generated SQL is correct.

## Dashboard Design Guidelines

### Visualization Selection

| Metric Type | Widget Type |
|-------------|-------------|
| Single KPI | Counter |
| Trend over time | Line chart |
| Category comparison | Bar chart (horizontal for many categories) |
| Proportions | Pie chart (max 5-6 slices) |
| Distribution | Histogram |
| Top N ranking | Horizontal bar chart |
| Geographic | Choropleth map |
| Detailed data | Table with conditional formatting |

### Layout Best Practices

- Place KPI counters at the top of each page
- Use consistent color schemes across pages
- Group related visualizations together
- Add filter widgets for date range and key dimensions
- Keep each page focused on one domain or theme

## Common Issues

| Issue | Solution |
|-------|----------|
| **"Invalid widget definition" error** | SQL query column names don't match widget field names |
| **Dashboard shows no data** | Gold layer tables may be empty; check pipeline ran successfully |
| **Genie gives wrong answers** | Add more specific sample questions referencing actual column names |
| **Slow dashboard load** | Optimize gold layer tables with `OPTIMIZE` and `ZORDER` |

## Related Skills

- [deploy-pipelines](../deploy-pipelines/SKILL.md) - Previous step
- [generate-insights-app](../generate-insights-app/SKILL.md) - Next step
