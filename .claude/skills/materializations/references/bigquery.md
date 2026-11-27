# BigQuery Materializations

## view

Standard view. Recomputed on every query. No storage.

```sql
{{ config(materialized='view') }}
```

## table

`CREATE OR REPLACE TABLE AS`. Standard, with extensive config:

```sql
{{ config(
    materialized='table',
    partition_by={
      'field': 'event_date',
      'data_type': 'date',
      'granularity': 'day'
    },
    cluster_by=['user_id', 'product_id'],
    require_partition_filter=true,
    partition_expiration_days=730,
    labels={'team': 'analytics'}
) }}
```

Always set `partition_by` on tables over ~10GB. `require_partition_filter=true` is a high-leverage cost guardrail.

## incremental

Default `incremental_strategy='merge'`. Alternatives: `insert_overwrite`.

### `merge` strategy

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge',
    partition_by={'field': 'event_date', 'data_type': 'date'},
    on_schema_change='append_new_columns'
) }}
```

BigQuery's `MERGE` requires a partition filter when `require_partition_filter=true` is set on the target. Add the filter explicitly in the incremental block:

```sql
{% if is_incremental() %}
where event_date >= date_sub(current_date, interval 3 day)
  and event_date <= current_date
{% endif %}
```

### `insert_overwrite` strategy

Replaces entire partitions atomically. Faster than merge for partition-aligned updates.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='insert_overwrite',
    partition_by={'field': 'event_date', 'data_type': 'date'},
    partitions=['2024-01-01', '2024-01-02']    -- explicit partition list
) }}
```

Use when:

- Source delivers data partition-by-partition.
- You want atomic per-partition updates.
- The cost of a `MERGE` (which scans the whole partition before writing) is too high.

For a dynamic partition list:

```sql
{% set partitions_to_replace = [
    'date_sub(current_date, interval 1 day)',
    'current_date'
] %}

{{ config(
    materialized='incremental',
    incremental_strategy='insert_overwrite',
    partition_by={'field': 'event_date', 'data_type': 'date'},
    partitions=partitions_to_replace
) }}
```

## ephemeral

Inlined as a CTE.

## materialized_view

BigQuery MVs auto-refresh as the base table changes. Cost: storage + slot time on refresh. Restrictions:

- Single base table or simple joins.
- Limited window functions.
- Limited aggregations.

```sql
{{ config(
    materialized='materialized_view',
    on_configuration_change='apply',
    enable_refresh=true,
    refresh_interval_minutes=30
) }}
```

When MVs work well, they're the cheapest way to serve pre-aggregated dashboards on BigQuery.

## BigQuery-specific config flags

| Flag | What it does |
|---|---|
| `partition_by` | Define partitioning. Required for large tables. |
| `cluster_by` | Up to 4 clustering columns. |
| `require_partition_filter` | Force queries to include a partition filter. Big cost guard. |
| `partition_expiration_days` | Auto-delete partitions older than N days. |
| `labels` | Map for cost attribution. |
| `hours_to_expiration` | Set a TTL on the table. |
| `kms_key_name` | Customer-managed encryption key. |

## Common gotchas

1. **No partition filter in incremental block** with `require_partition_filter=true` set. Query fails. Always include `where <partition_col> >= ...`.
2. **`MERGE` scanning the whole table** because the target isn't partitioned. Always partition the target.
3. **MV with unsupported SQL.** BigQuery silently rebuilds the MV fully on each refresh. Check `INFORMATION_SCHEMA.MATERIALIZED_VIEWS` for `last_refresh_status`.
4. **Cross-region `ref()`s.** Source dataset and target dataset in different regions causes failures or expensive cross-region copies.
5. **`insert_overwrite` with overlapping partition lists.** Last-writer-wins; can lose data. Use precise partition predicates.
