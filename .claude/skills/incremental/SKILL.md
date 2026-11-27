---
name: incremental
description: >
  Design dbt incremental models — choose the right strategy (merge, append, delete+insert, microbatch), guarantee
  idempotency, and handle late-arriving data. Use when the user asks "make this incremental", "what merge strategy
  should I use?", "how do I handle late-arriving rows?", "my incremental model is double-counting", "what is the
  unique_key for?", "use microbatch", or is debugging an incremental run.
metadata:
  version: "0.1.0"
---

# Design Incremental Models

Incremental models trade simplicity for speed and cost. Done right, they cut runtime and warehouse spend dramatically. Done wrong, they silently corrupt data. Most production data quality issues at scale trace back to incremental models, so design conservatively.

## Before going incremental, verify it's worth it

Ask:

1. **Is full refresh actually slow?** Time `dbt run --full-refresh --select <model>`. If it's under a few minutes and runs once a day, leave it as `table`.
2. **Is there a reliable way to identify new/changed rows?** A monotonically increasing column (`created_at`, `updated_at`, `event_timestamp`, an event sequence) is required.
3. **Is the upstream data append-only, or do rows update?** This determines the strategy.

If any answer is "no" or "I'm not sure", do not make this model incremental yet.

## The four incremental strategies

### `append`

New rows are inserted; nothing is updated. Fastest, simplest, cheapest.

- Use when: source is event-style, rows are immutable, no late-arriving updates.
- Don't use when: the same `unique_key` can be re-emitted with new values.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='append'
) }}

select * from {{ ref('stg_events__page_views') }}
{% if is_incremental() %}
  where event_at > (select max(event_at) from {{ this }})
{% endif %}
```

### `merge`

Rows are matched on `unique_key`; matches are updated, non-matches are inserted. The default on Snowflake, BigQuery, and Databricks.

- Use when: rows can update (CDC streams, mutable transactions, late-arriving deltas).
- Don't use when: there's no reliable unique key, or you have so many duplicate keys that the merge is expensive.

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge',
    on_schema_change='append_new_columns'
) }}

select * from {{ ref('stg_shopify__orders') }}
{% if is_incremental() %}
  where updated_at >= dateadd('day', -3, (select max(updated_at) from {{ this }}))
{% endif %}
```

The 3-day lookback handles late-arriving updates. Tune the window based on observed lag in the source.

### `delete+insert`

dbt deletes any rows in the target that match the new batch's `unique_key`, then inserts the batch. The default on Postgres and Redshift.

- Use when: merge isn't supported or is expensive on the adapter.
- Behavior is equivalent to `merge` for most cases.

### `microbatch` (dbt 1.9+)

dbt processes the incremental window in fixed time-bucket batches (hourly, daily). Each batch is independent and idempotent. Backfills, reruns, and parallel runs all behave correctly.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='microbatch',
    event_time='event_at',
    batch_size='day',
    lookback=2,
    begin='2023-01-01'
) }}

select * from {{ ref('stg_events__page_views') }}
```

`microbatch` is the strongest model for high-volume event data. The framework handles partition selection; you don't write `is_incremental()` blocks. Use it on adapters that support it (Snowflake, BigQuery, Databricks, Postgres) when the data is event-time-bucketable.

## The `unique_key` rule

For `merge` and `delete+insert`, `unique_key` must be **truly unique** within the target table. If it's not:

- `merge` will fail (or worse, silently produce non-deterministic results).
- `delete+insert` will delete *all* matching rows and insert the new batch — corrupting history.

If you can't find a single unique column, build one with `dbt_utils.generate_surrogate_key`:

```sql
{{ dbt_utils.generate_surrogate_key(['order_id', 'order_line_id']) }} as order_line_pk
```

Test the uniqueness with a `unique` test on the model. Always.

## The lookback window

Most incremental filters look like:

```sql
where updated_at > (select max(updated_at) from {{ this }})
```

This is wrong if any source row can arrive late. The fix is a lookback:

```sql
where updated_at >= dateadd('day', -3, (select max(updated_at) from {{ this }}))
```

Pick the lookback by observing source lag. If you don't know, start with 3 days and tune. With `microbatch`, the `lookback` config does this for you.

## Backfills and full refresh

Always provide a way to reset:

```bash
# Rebuild the model from scratch, ignoring incremental logic
dbt run --select fct_orders --full-refresh
```

For very large tables where `--full-refresh` is impossibly slow, use `microbatch` (which can replay specific time windows) or implement a batched backfill macro. See `references/advanced.md`.

## On-schema-change

When a new column appears in the upstream model:

```yaml
on_schema_change: 'append_new_columns'   # default — adds new columns, fills NULL for old rows
on_schema_change: 'sync_all_columns'     # adds new and removes dropped columns
on_schema_change: 'fail'                 # error out — safest in regulated environments
on_schema_change: 'ignore'               # legacy default, never recommended
```

Pick `append_new_columns` for most analytical use cases. `fail` if you have a strict change-control process.

## Idempotency checklist

A correct incremental model satisfies all of:

1. Re-running the same window produces the same target rows.
2. Re-running with a wider window produces the same target rows.
3. The target row count and totals match a `--full-refresh` build, within a documented tolerance.
4. There is a `unique` test on `unique_key`.
5. There is a `not_null` test on the partitioning column (`event_at`, `updated_at`).

Test all of these before declaring the model production-ready.

## Common failure modes

- **Double-counting after a backfill** — caused by `incremental_strategy='append'` when rows can update. Switch to `merge`.
- **Missing rows after a source delay** — too tight a lookback window. Widen it.
- **Slow merges over time** — the target is unpartitioned/unclustered. Add partitioning on `event_at` or clustering on `unique_key`.
- **Schema drift breaking runs** — `on_schema_change: 'ignore'`. Switch to `'append_new_columns'`.
- **Non-deterministic results** — `unique_key` isn't actually unique. Add a uniqueness test and fix.

## Adapter notes

- `references/snowflake.md` — `merge` cost behavior, micro-partition pruning, clustering keys for incremental targets.
- `references/bigquery.md` — `merge` slot cost, partitioned target tables, partition expiration interplay.
- `references/databricks.md` — Delta Lake `MERGE`, file compaction, deletion vectors.
- `references/postgres-redshift.md` — `delete+insert` patterns, vacuum/analyze cadence.

## Additional resources

- `references/strategies.md` — full comparison of the four strategies with cost and correctness tradeoffs.
- `references/idempotency.md` — formal definitions, test patterns, common bugs.
- `references/microbatch.md` — `microbatch` strategy deep dive, backfill replay patterns.
- `references/late-arriving-data.md` — handling rows that arrive days or weeks after their event time.
