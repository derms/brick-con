---
name: generate-insights-app
description: "Run Genie deep research to generate 10 key insights (including cost reduction and profit growth), then deploy a stylish Apeiron-inspired Databricks App to display them."
---

# Generate Insights App

Use the Genie Space to conduct deep research across the unified data model, generating 10 key business insights. Deploy results as a premium, Apeiron VC-inspired Databricks App.

## When to Use This Skill

Use after `/create-analytics` has created the Genie Space and dashboard. This is the final phase of the unified data model workflow.

## MCP Tools Used

| Tool | Purpose |
|------|---------|
| `ask_genie` | Deep research - 10 targeted questions to the Genie Space |
| `execute_sql` | Supporting data queries for insight details |

## Referenced Skills

- `databricks-app-python` - Databricks App deployment patterns
- `databricks-genie` - Genie Conversation API

## Workflow

### Step 1: Deep Research via Genie

Ask 10 targeted research questions to the Genie Space. Each question should probe a different dimension of the data:

```python
research_questions = [
    # REQUIRED: Cost reduction
    {
        "id": "cost_reduction",
        "title": "Cost Reduction Opportunities",
        "question": "What are the top areas where we are spending the most? Which cost categories have grown fastest? What patterns suggest waste or inefficiency?",
        "icon": "TrendingDown"
    },
    # REQUIRED: Profit growth
    {
        "id": "profit_growth",
        "title": "Revenue & Profit Growth",
        "question": "Which products, segments, or regions have the highest growth potential? What cross-sell or upsell patterns exist in the data?",
        "icon": "TrendingUp"
    },
    # Additional insights
    {
        "id": "customer_segments",
        "title": "Customer Segmentation",
        "question": "What distinct customer segments exist? How do they differ in behavior, value, and retention?",
        "icon": "Users"
    },
    {
        "id": "top_performers",
        "title": "Top Performers",
        "question": "What are the top 10 performing products/services by revenue and margin? What makes them successful?",
        "icon": "Award"
    },
    {
        "id": "seasonal_trends",
        "title": "Seasonal Patterns",
        "question": "What seasonal or cyclical patterns exist in the data? When are peak and off-peak periods?",
        "icon": "Calendar"
    },
    {
        "id": "anomalies",
        "title": "Anomalies & Outliers",
        "question": "What unusual patterns, spikes, or drops exist in the data? Are there any data quality concerns?",
        "icon": "AlertTriangle"
    },
    {
        "id": "geographic",
        "title": "Geographic Distribution",
        "question": "How does performance vary by region or geography? Where are the strongest and weakest markets?",
        "icon": "Globe"
    },
    {
        "id": "retention",
        "title": "Customer Retention",
        "question": "What is the customer retention rate? Which segments have the highest churn? What predicts customer loss?",
        "icon": "Heart"
    },
    {
        "id": "efficiency",
        "title": "Operational Efficiency",
        "question": "What operational metrics indicate efficiency or bottlenecks? Where can processes be streamlined?",
        "icon": "Zap"
    },
    {
        "id": "forecast",
        "title": "Growth Forecast",
        "question": "Based on current trends, what is the projected trajectory for key metrics over the next 12 months?",
        "icon": "BarChart2"
    }
]
```

For each question:

```python
result = ask_genie(
    space_id="<genie_space_id>",
    question=q["question"],
    timeout_seconds=120
)
```

### Step 2: Structure Insight Results

For each Genie response, extract and structure:

```json
{
    "id": "cost_reduction",
    "title": "Cost Reduction Opportunities",
    "icon": "TrendingDown",
    "summary": "3-4 sentence executive summary from Genie response",
    "key_metric": "$2.4M",
    "key_metric_label": "Potential Annual Savings",
    "supporting_data": [
        {"label": "Highest Cost Category", "value": "Logistics (34%)"},
        {"label": "Fastest Growing Cost", "value": "Cloud Infrastructure (+47% YoY)"},
        {"label": "Efficiency Opportunity", "value": "Consolidate 3 redundant vendors"}
    ],
    "sql": "SELECT ... (the SQL Genie generated)",
    "chart_data": [...]
}
```

Write all 10 insights to `insights.json`.

### Step 3: Deploy Apeiron-Style App

The app template is in `app-template/`. It implements a premium design inspired by [apeiron.vc/fund-of-funds](https://apeiron.vc/fund-of-funds/):

**Design System:**
- Deep navy/charcoal backgrounds (#0a0f1c, #111827)
- White text with subtle gray secondary (#9ca3af)
- Accent gradients (blue-purple: #3b82f6 to #8b5cf6)
- Generous whitespace (5rem+ between sections)
- Large hero counters for headline KPIs (48-64px font)
- Card-based insight layout with hover effects
- Sticky navigation bar
- Smooth scroll animations
- Clean hierarchical typography (Inter font family)

**Setup:**
```bash
cd app-template

# Backend
uv sync

# Frontend
cd frontend && npm install && npm run build && cd ..

# Generate requirements.txt for deployment
uv export --no-hashes > requirements.txt
```

**Copy insights data:**
```bash
cp ../insights.json frontend/src/data/insights.json
```

**Configure app.yaml:**
```yaml
command:
  - uvicorn
  - app:app
  - --host
  - "0.0.0.0"
  - --port
  - "8000"

resources:
  - name: sql-warehouse
    sql_warehouse:
      id: "<warehouse_id>"
      permission: CAN_USE
```

**Deploy:**
```bash
databricks apps create unified-insights --profile <profile>
databricks apps deploy unified-insights --source-code-path . --profile <profile>
```

### Step 4: Verify Deployment

Once deployed, the app URL will be:
```
https://<workspace>.cloud.databricks.com/apps/unified-insights
```

Test that:
1. All 10 insight cards render correctly
2. Hero KPIs display at the top
3. Smooth scrolling works between sections
4. Charts render with correct data
5. Mobile responsive layout works

## App Template Structure

```
app-template/
├── app.yaml                 # Databricks app config
├── app.py                   # FastAPI backend - serves insights API
├── pyproject.toml           # Python dependencies
├── frontend/
│   ├── package.json         # React + Tailwind + Recharts
│   ├── vite.config.ts       # Vite config with API proxy
│   ├── tailwind.config.js   # Custom theme (navy palette)
│   └── src/
│       ├── App.tsx           # Main app with routing
│       ├── data/
│       │   └── insights.ts   # Insight type definitions
│       ├── components/
│       │   ├── NavBar.tsx     # Sticky nav with scroll spy
│       │   ├── HeroSection.tsx # Large KPI counters
│       │   ├── InsightCard.tsx # Individual insight card
│       │   └── DataViz.tsx    # Recharts wrapper
│       └── styles/
│           └── globals.css    # Theme, animations, typography
```

## Common Issues

| Issue | Solution |
|-------|----------|
| **Genie timeout on complex questions** | Increase timeout_seconds or simplify the question |
| **Genie can't answer a question** | Rephrase with specific column/table references |
| **App deploy fails** | Check `.gitignore` excludes `node_modules/` and `.venv/` |
| **Charts don't render** | Verify `insights.json` has correct `chart_data` format |
| **Frontend build fails** | Run `npm install` in `frontend/` directory first |

## Related Skills

- [create-analytics](../create-analytics/SKILL.md) - Previous step (dashboard + Genie Space)
