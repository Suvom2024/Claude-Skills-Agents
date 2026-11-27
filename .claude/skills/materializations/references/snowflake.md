# Snowflake Materializations

Snowflake supports every dbt materialization plus two adapter-specific options: dynamic tables and a constrained materialized view.

## view

Standard `CREATE OR REPLACE VIEW`. Uses no storage. Recomputed every query.

```sql
{{ config(materialized='view') }}
```

Cheap default for staging models. Avoid for marts queried by many dashboards.

## table

`CREATE OR REPLACE TABLE AS`. Rebuilt fully on every `dbt run`.

Configurable options:

```sql
{{ config(
    materialized='table',
    cluster_by=['order_date', 'customer_id'],
    transient=true,                      -- skip Time Travel for cost savings
    automatic_clustering=true,
    snowflake_warehouse='TRANSFORMING_M' -- model-specific warehouse override
) }}
```

`transient=true` removes Time Travel and Fail-safe storage — appropriate for derived tables (you can rebuild them) but not for raw or audit data.

## incremental

Default `incremental_strategy='merge'`. Other options: `append`, `delete+insert`.

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge',
    cluster_by=['order_date'],
    on_schema_change='append_new_columns'
) }}
```

Snowflake's `MERGE` reads the matched micro-partitions and rewrites them. Clustering on `unique_key` (or its prefix) keeps merge costs proportional to changed rows, not full table size.

## ephemeral

Inlined as a CTE. Same on every adapter.

## materialized_view

Snowflake's MV has restrictions:

- Single base table only.
- Limited to certain aggregations.
- No outer joins, no window functions, no UDFs.
- Costs serverless compute on every base-table change.

```sql
{{ config(materialized='materialized_view') }}
```

Use sparingly. Most use cases are better served by `incremental` or dynamic tables.

## dynamic_table (Snowflake-specific)

A managed continuously-refreshed table. Snowflake re-evaluates the SQL on a target lag and persists the result.

```sql
{{ config(
    materialized='dynamic_table',
    target_lag='5 minutes',
    snowflake_warehouse='ANALYTICS_XS',
    refresh_mode='auto'
) }}
```

Configuration:

| Option | Values | Default |
|---|---|---|
| `target_lag` | `'1 minute'` to `'30 days'`, or `'downstream'` | required |
| `snowflake_warehouse` | warehouse name | required |
| `refresh_mode` | `auto`, `incremental`, `full` | `auto` |

**Cost model**: dynamic tables are billed by the warehouse running the refresh. Bursty source data with a short `target_lag` can be expensive. Always benchmark vs incremental before adopting widely.

**When dynamic tables win**:

- Sub-15-minute freshness on dashboards.
- Steady source change rate.
- Downstream tables form a chain that can use `target_lag='downstream'` to cascade.

**When dynamic tables lose**:

- Large bursty source changes (incremental cheaper).
- Sub-minute freshness needs (consider streaming/Snowpipe instead).
- Need explicit refresh control.

## Snowflake-specific config flags

| Flag | What it does |
|---|---|
| `transient` | Skip Time Travel for derived tables. Cheaper. |
| `cluster_by` | Define clustering keys. Up to 4 columns. |
| `automatic_clustering` | Enable Snowflake's auto-reclustering service. |
| `snowflake_warehouse` | Use a specific warehouse for this model. |
| `query_tag` | Set `QUERY_TAG` for cost attribution. |
| `external_volume` | For external (S3) tables. |
| `secure` | Create as `SECURE VIEW` to hide source SQL from users. |

## Common gotchas

1. **Forgetting `transient=true`** on heavy intermediate tables. Time Travel storage adds up.
2. **`cluster_by` on a tiny table.** Pointless overhead.
3. **Dynamic table chains with mismatched lags.** A 1-minute table feeding a 5-minute table is worse than two 5-minute tables. Use `target_lag='downstream'`.
4. **Materialized view that doesn't qualify.** Snowflake silently rebuilds the MV fully on each refresh, defeating the purpose. Verify with `SHOW MATERIALIZED VIEWS`.
