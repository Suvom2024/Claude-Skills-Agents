---
name: materializations
description: >
  Choose the right dbt materialization — view, table, ephemeral, incremental, dynamic table, materialized view —
  accounting for adapter behavior, model size, refresh latency, and cost. Use when the user asks "what materialization
  should I use?", "should this be a view or a table?", "is this model worth making incremental?", "convert this to a
  dynamic table", or is configuring `+materialized` in `dbt_project.yml`.
metadata:
  version: "0.1.0"
---

# Choose a Materialization

The materialization determines *how* dbt persists a model in the warehouse. Wrong choice means slow runs, bloated cost, or stale data. The decision is rarely subtle — these rules cover ~95% of cases.

## The decision tree

Ask these questions in order:

1. **Is the model small and queried rarely?** → `view`. No storage cost, always fresh.
2. **Is it queried often, recompute is cheap, and freshness can be once-per-run?** → `table`.
3. **Is it queried often, but recompute is expensive (large rowcount or slow joins)?** → `incremental` (if rows are append-only or have a reliable updated_at) or `materialized view` / `dynamic table` (if the warehouse supports continuous refresh).
4. **Is the model only used internally by other models, never queried directly?** → `ephemeral`.

If you're not sure, start with `view`. Only escalate when there's evidence (slow downstream queries, slow `dbt run`, observable cost).

## Materialization reference

### view

A `CREATE VIEW` in the warehouse. The model is recomputed every time it's queried.

- **When to use:** staging models, lightweight transforms, small intermediates.
- **When to avoid:** wide joins or aggregations queried by many downstream models — every downstream query pays the cost.
- **dbt config:** `{{ config(materialized='view') }}` or set in `dbt_project.yml`.

### table

A `CREATE TABLE AS` rebuilt every `dbt run`. Materialized once, queried fast.

- **When to use:** marts, anything that powers BI, anything queried more than once between runs.
- **When to avoid:** very large tables where full refresh dominates run time. Move to `incremental`.
- **Cost note:** you pay storage for the result and compute for the rebuild every run.

### ephemeral

The model is inlined as a CTE in any model that `ref()`s it. No physical object in the warehouse.

- **When to use:** small intermediate building blocks reused in 2–4 places.
- **When to avoid:** chains longer than 3 ephemerals (compile output gets unreadable; debugging is painful), models that need to be inspected or tested directly, anything ref'd by 5+ downstreams (the same SQL is recompiled into all of them).
- **Cost note:** zero storage but the underlying SQL runs once per consumer query.

### incremental

dbt rebuilds only the new/changed rows on each run, merging or appending into the existing table.

- **When to use:** large fact tables (events, transactions, logs) with a reliable timestamp or sequence.
- **When to avoid:** dimensions that change retroactively across all rows; small tables where `table` is fine; any case where you can't reliably identify which rows are new.
- **dbt config:**
  ```sql
  {{ config(
      materialized='incremental',
      unique_key='order_id',
      on_schema_change='append_new_columns'
  ) }}

  select * from {{ ref('int_orders__joined_with_items') }}

  {% if is_incremental() %}
    where updated_at >= (select coalesce(max(updated_at), '1900-01-01') from {{ this }})
  {% endif %}
  ```
- See the `incremental` skill for strategy selection (merge vs append vs delete+insert vs microbatch) and idempotency patterns.

### dynamic table (Snowflake)

A managed continuously-refreshed table. Snowflake re-evaluates the SQL on a target lag and persists the result.

- **When to use:** near-real-time use cases on Snowflake where you want sub-minute freshness without an explicit dbt run cadence.
- **When to avoid:** Cost is hard to predict and to attribute. Don't use for everything just because they're convenient.
- **dbt config:**
  ```sql
  {{ config(
      materialized='dynamic_table',
      target_lag='5 minutes',
      snowflake_warehouse='analytics_xs'
  ) }}
  ```
- See `references/snowflake.md` for the full rules and gotchas.

### materialized view

A warehouse-managed materialization that updates incrementally, supported in BigQuery, Snowflake (with constraints), Databricks (Unity Catalog), Postgres, and Redshift.

- **When to use:** simple aggregations on a single base table where the warehouse handles refresh efficiently.
- **When to avoid:** complex multi-table joins (most warehouses restrict what's MV-eligible), anything where you need control over refresh timing.
- **dbt config:** `{{ config(materialized='materialized_view') }}`. Restrictions vary by adapter — read the adapter reference before adopting.

## Adapter behavior summary

| Materialization | Snowflake | BigQuery | Databricks | Postgres / Redshift |
|---|---|---|---|---|
| view | yes | yes | yes | yes |
| table | yes | yes | yes | yes |
| incremental | yes (merge default) | yes (merge default) | yes (merge default) | yes (delete+insert default on Postgres; merge on Redshift via append+swap) |
| ephemeral | yes | yes | yes | yes |
| materialized_view | yes (limited) | yes | yes (Unity Catalog) | yes |
| dynamic_table | yes | no | streaming tables (similar concept) | no |

Detail and gotchas per adapter:

- `references/snowflake.md` — dynamic tables, MV restrictions, micro-partition pruning implications.
- `references/bigquery.md` — partition-aware materialization, MV refresh limits, slot consumption.
- `references/databricks.md` — Delta Lake, liquid clustering, streaming tables, photon.
- `references/postgres-redshift.md` — index-based optimization, `vacuum`/`analyze`, sortkey/distkey for Redshift.

## Setting defaults at scale

In `dbt_project.yml`, configure defaults per layer rather than per model:

```yaml
models:
  my_project:
    staging:
      +materialized: view
    intermediate:
      +materialized: ephemeral
    marts:
      +materialized: table
      core:
        +materialized: incremental    # override for high-volume folders
```

Override in the model file only when the model breaks the layer pattern.

## Migration patterns

- **view → table:** trivial. Change config, run.
- **table → incremental:** one-time backfill, then incremental forever. See `references/advanced.md`.
- **table → dynamic_table (Snowflake):** evaluate cost first; dynamic tables can be pricier than well-tuned incremental.
- **incremental → table:** drop the table, change config, full refresh. Easier than the reverse.

## Common mistakes

1. Defaulting marts to `view`. BI queries pay the recompute cost on every load — extremely expensive.
2. Making everything `incremental` because it sounds advanced. Incremental is *complexity*. Use it when there's a measurable win.
3. Long chains of `ephemeral`. Compile output explodes; one `view` in the middle fixes 90% of the pain.
4. Setting `materialized` in three places (`dbt_project.yml`, model config, command-line flag) and getting confused which wins. Model config wins; command-line flag overrides; `dbt_project.yml` is the default.

## Additional resources

- `references/basics.md` — explanation of each materialization in plain language with diagrams.
- `references/advanced.md` — patterns for migration between materializations, blue/green deploys, zero-copy clones, swap patterns.
- `references/snowflake.md`, `references/bigquery.md`, `references/databricks.md`, `references/postgres-redshift.md` — adapter-specific behavior, options, and gotchas.
