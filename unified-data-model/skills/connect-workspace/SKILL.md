---
name: connect-workspace
description: "Authenticate with Databricks and select a SQL warehouse. First step in the unified data model workflow."
---

# Connect Workspace

Authenticate with a Databricks workspace and select a SQL warehouse for subsequent operations.

## When to Use This Skill

Use this skill as the first step before any unified data model operation. It establishes the authenticated session and warehouse context that all other skills depend on.

## MCP Tools Used

| Tool | Purpose |
|------|---------|
| `list_warehouses` | List available SQL warehouses |
| `get_best_warehouse` | Auto-select the best available warehouse |
| `execute_sql` | Validate connectivity |

## Workflow

### Step 1: Authenticate with Databricks CLI

Check if an authenticated profile exists:

```bash
databricks auth profiles
```

If no profile exists or the user needs a new one:

```bash
databricks auth login --host <workspace-url> --profile <profile-name>
```

Verify authentication:

```bash
databricks current-user me --profile <profile-name>
```

### Step 2: Select SQL Warehouse

List available warehouses:

```python
list_warehouses()
```

Present the user with available warehouses and let them choose, or auto-select:

```python
get_best_warehouse()
```

### Step 3: Validate Connectivity

Run a simple validation query:

```python
execute_sql("SELECT current_catalog(), current_schema(), current_user()")
```

### Step 4: Store Context

Save the workspace context for subsequent skills:
- Profile name
- Workspace URL
- Warehouse ID
- Current user email

Write this to `.unified-model-context.json` in the project root:

```json
{
  "profile": "my-profile",
  "workspace_url": "https://my-workspace.cloud.databricks.com",
  "warehouse_id": "abc123",
  "user_email": "user@example.com",
  "connected_at": "2026-03-05T10:00:00Z"
}
```

## Prerequisites

- Databricks CLI v0.229.0+ installed
- Access to a Databricks workspace
- At least one SQL warehouse available

## Common Issues

| Issue | Solution |
|-------|----------|
| **No profiles found** | Run `databricks auth login --host <url>` |
| **Token expired** | Re-run `databricks auth login --profile <profile>` |
| **No warehouses available** | Create a SQL warehouse in the workspace UI or via CLI |
| **Warehouse stopped** | The `get_best_warehouse` tool prefers running warehouses; a stopped warehouse will auto-start on first query |

## Related Skills

- [configure-sources](../configure-sources/SKILL.md) - Next step: discover and connect data sources
