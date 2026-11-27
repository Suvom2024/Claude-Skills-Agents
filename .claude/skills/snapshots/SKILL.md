---
name: snapshots
description: >
  Capture slowly changing dimensions (SCD type 2) safely with dbt snapshots — choose between timestamp and check
  strategies, handle hard deletes, and avoid common gotchas. Use when the user asks "set up a snapshot", "track changes
  to this table", "implement SCD type 2", "snapshot a dimension", "how do I capture history?", or "use the check
  strategy vs timestamp strategy".
metadata:
  version: "0.1.0"
---

# Design dbt Snapshots

Snapshots track how rows in a table change over time. dbt records each version of a row with `dbt_valid_from` / `dbt_valid_to` columns — a textbook SCD type 2. Snapshots are powerful and rarely needed: most tables either don't change, or are already a CDC feed. Use snapshots when neither is true.

## When to use a snapshot

Use a snapshot when **all** of these hold:

1. The source table is mutable (rows update in place).
2. The source has no built-in history table or CDC stream.
3. You need to answer "what was this row at point T in the past?"

If the source already has CDC (Fivetran HVR, Debezium, native database CDC), build on the CDC stream instead — it has stronger guarantees and finer time resolution.

If the table is immutable (event logs, transactions), you don't need a snapshot at all — the data already is its own history.

## The two strategies

### `timestamp` strategy

Use when the source has a reliable, monotonic `updated_at` column. dbt detects changes by comparing the current `updated_at` to the snapshot's existing `updated_at`. Cheap, simple, robust.

```sql
{% snapshot orders_snapshot %}

{{
    config(
      target_schema='snapshots',
      unique_key='order_id',
      strategy='timestamp',
      updated_at='updated_at',
      invalidate_hard_deletes=true,
    )
}}

select * from {{ source('shopify', 'orders') }}

{% endsnapshot %}
```

This is the default and best choice when available.

### `check` strategy

Use when the source has no `updated_at`. dbt hashes the watched columns and compares to the snapshot's hash. More expensive (full row comparison), but works on any table.

```sql
{% snapshot customers_snapshot %}

{{
    config(
      target_schema='snapshots',
      unique_key='customer_id',
      strategy='check',
      check_cols=['email', 'plan_tier', 'shipping_country'],
    )
}}

select * from {{ source('crm', 'customers') }}

{% endsnapshot %}
```

Set `check_cols` to the smallest set of columns you actually need to track changes for. Don't use `check_cols='all'` unless you genuinely want every column tracked — it dramatically increases snapshot churn (and storage) when the source has volatile columns you don't care about.

## How dbt stores snapshots

Each row gets four bookkeeping columns:

| Column | Meaning |
|---|---|
| `dbt_scd_id` | Surrogate key, unique per version |
| `dbt_updated_at` | The `updated_at` value (timestamp strategy) or run timestamp (check strategy) |
| `dbt_valid_from` | When this version became active |
| `dbt_valid_to` | When this version was superseded (NULL = current) |

To query "the row as of date T":

```sql
select *
from {{ ref('orders_snapshot') }}
where '2024-01-15' >= dbt_valid_from
  and ('2024-01-15' < dbt_valid_to or dbt_valid_to is null)
```

For a current-state view: `where dbt_valid_to is null`.

## Hard deletes

By default, dbt does not detect when a row disappears from the source — the snapshot just freezes the last seen version. Set `invalidate_hard_deletes=true` to mark deleted rows with a non-null `dbt_valid_to` on the run when they go missing.

Use this when the source legitimately deletes rows and you want the snapshot to reflect that. Don't use it when the source can have transient gaps (filtered queries, replication lag) — you'll get false-positive deletes.

## Cadence

Snapshots run via `dbt snapshot`, which is **separate** from `dbt run`. Schedule it independently, ideally on the cadence at which your source actually changes:

- Source updates hourly → snapshot hourly.
- Source updates daily → snapshot daily.
- Source updates rarely but unpredictably → snapshot daily anyway, with `error_after` freshness on the source.

`dbt build` includes snapshots in the DAG and runs them in the right order.

## Where snapshots live

Two valid patterns:

1. **`snapshots/` at project root** (default) — snapshots are written as their own thing, separate from `models/`. Run with `dbt snapshot`. Most projects use this.

2. **Snapshots as the input to staging** — snapshot the raw source, then build a `stg_<source>__<entity>` view on top of the snapshot. This makes history available throughout the project. Recommended for any source where history matters downstream.

```
models/
  staging/
    shopify/
      stg_shopify__orders.sql        ← reads from snapshot
snapshots/
  shopify/
    shopify__orders_snapshot.sql     ← reads from source
```

## Common mistakes

1. **Snapshotting an event log.** Events don't change; you don't need history-of-history. Just incremental.
2. **`check_cols='all'` on a wide table.** Every meaningless column change creates a new version. Pick the columns that matter.
3. **`unique_key` not actually unique.** Same disaster as incremental models — silent corruption. Add a `unique` test to the snapshot.
4. **Running `dbt run` and forgetting `dbt snapshot`.** Use `dbt build` so both happen together, or wire both into your scheduler.
5. **Resetting snapshots casually.** Dropping a snapshot deletes irrecoverable history. Treat snapshot tables as a permanent record. If you must rebuild, clone the existing snapshot first.

## Performance

Snapshots scan the entire source each run, then compare against the existing snapshot. For very large sources:

- Use the `timestamp` strategy whenever possible — comparison is cheap.
- Pre-filter the source in the snapshot SQL if you only care about a subset.
- On Snowflake/BigQuery/Databricks, the snapshot table grows over time; cluster or partition by `dbt_valid_from` so as-of queries stay fast.
- Consider archival: very old historical versions can be moved to cheaper storage tiers if your warehouse supports it.

## Testing snapshots

```yaml
version: 2

snapshots:
  - name: orders_snapshot
    columns:
      - name: dbt_scd_id
        tests:
          - unique
          - not_null
      - name: order_id
        tests:
          - not_null
```

Add a relationship-style test to confirm every `order_id` in the source has at least one snapshot row.

## Additional resources

- `references/strategies.md` — head-to-head of timestamp vs check, with concrete examples and benchmark numbers.
- `references/gotchas.md` — non-obvious failures: schema drift, late-arriving updates, source backfills, snapshot resets.
- `references/querying-snapshots.md` — patterns for as-of queries, current-state views, change-detection joins, and exposing snapshots to BI.
