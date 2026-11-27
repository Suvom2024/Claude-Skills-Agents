# Snowflake Incremental Models

## Default strategy: merge

Snowflake's `MERGE INTO` is the dbt default. It scans matching micro-partitions, identifies changed rows, and rewrites only those partitions.

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge',
    cluster_by=['order_date'],
    on_schema_change='append_new_columns'
) }}
```

## Cost behavior

The cost of `MERGE` on Snowflake is dominated by:

1. The number of micro-partitions scanned to find matching rows.
2. The number of micro-partitions rewritten.

Both improve dramatically with clustering on `unique_key` or columns correlated with insertion order. Without clustering, a `MERGE` on a 1B-row table can scan the whole table.

## Clustering for incremental targets

Cluster by the column that defines insertion order:

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    cluster_by=['order_date']                 -- typical: timestamp column
) }}
```

For high-volume incrementals, also enable automatic clustering at the warehouse level:

```sql
alter table fct_orders resume recluster;
```

Or set `automatic_clustering=true` in the model config (works on the table once created).

## Late-arriving data

Stripe and similar sources emit late-arriving updates. Use a lookback window:

```sql
{{ config(
    materialized='incremental',
    unique_key='charge_id',
    incremental_strategy='merge'
) }}

select * from {{ ref('stg_stripe__charges') }}
{% if is_incremental() %}
where updated_at >= dateadd('day', -7, (select max(updated_at) from {{ this }}))
{% endif %}
```

7 days is a common starting point for billing data. Tune by observed source lag.

## merge_update_columns

By default, `MERGE` updates every column. To update only specific columns (preserving others on existing rows):

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    merge_update_columns=['amount_usd', 'order_status', 'updated_at']
) }}
```

Use case: an enrichment that should only refresh certain fields without overwriting human-curated columns.

## merge_exclude_columns

The complement: update everything except listed columns.

```sql
{{ config(
    merge_exclude_columns=['created_at']    -- preserve original creation timestamp
) }}
```

## delete+insert

Available as `incremental_strategy='delete+insert'`. Cheaper than `merge` when:

- The unique key is well-aligned with clustering.
- The number of changed rows is small relative to the matching partition count.

In practice, `merge` is usually fine on Snowflake. Switch to `delete+insert` only with measurement.

## append

Pure inserts, no updates.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='append'
) }}
```

For event-style data where rows are immutable and `unique_key` doesn't apply.

## microbatch (dbt 1.9+)

Works on Snowflake. The framework handles partition-by-time selection automatically.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='microbatch',
    event_time='event_at',
    batch_size='day',
    lookback=2,
    begin='2024-01-01'
) }}

select * from {{ ref('stg_events') }}
```

For high-volume event tables, microbatch is the strongest model — backfills, reruns, and parallelism all behave correctly.

## --full-refresh on Snowflake

Full refresh drops and rebuilds the table. For 100M+ row models on a small warehouse, this can take hours.

Strategies for big incremental tables:

1. **Microbatch with explicit `--event-time-start` and `--event-time-end`** — replay specific windows.
2. **Sized warehouse for backfill** — temporarily switch to a larger warehouse via env var, run full refresh, switch back.
3. **Scheduled monthly full refresh** — keeps the table consistent while normal incremental runs daily.

## Common gotchas

1. **Unclustered incremental target.** Each `MERGE` scans more partitions than necessary. Add `cluster_by`.
2. **`unique_key` not enforced unique.** `MERGE` raises an error or — worse — non-deterministic behavior. Add a `unique` test.
3. **`is_incremental()` filter referencing `{{ this }}` on a table that doesn't exist yet.** First run fails. The `is_incremental()` block guards against this; never use `{{ this }}` outside it.
4. **Time Travel costs on heavy incrementals.** Each run creates a new version. For derived tables, `transient=true` skips Time Travel.
5. **Recluster cost.** On tables with frequent updates, automatic clustering can be expensive. Monitor with `SYSTEM$CLUSTERING_INFORMATION`.
