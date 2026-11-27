# BigQuery Incremental Models

## Default strategy: merge

BigQuery's `MERGE` is dbt's default. It rewrites entire partitions touched by changes — so partitioning the target table is essential.

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge',
    partition_by={'field': 'event_date', 'data_type': 'date'},
    on_schema_change='append_new_columns'
) }}

select * from {{ ref('stg_events') }}
{% if is_incremental() %}
where event_date >= date_sub(current_date, interval 3 day)
  and event_date <= current_date
{% endif %}
```

## insert_overwrite — usually the better default on BigQuery

For partition-aligned updates, `insert_overwrite` is dramatically cheaper than `merge`:

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='insert_overwrite',
    partition_by={'field': 'event_date', 'data_type': 'date'}
) }}

select * from {{ ref('stg_events') }}
{% if is_incremental() %}
where event_date in (
    {% set partitions_to_replace = [
        'date_sub(current_date, interval 1 day)',
        'current_date'
    ] %}
    {{ partitions_to_replace | join(',') }}
)
{% endif %}
```

How it works: dbt writes to a temp table, then atomically replaces the listed partitions in the target. No row-by-row matching, no whole-table scan.

When `insert_overwrite` wins:

- Source delivers data partition-by-partition.
- Most rows in the affected partitions need to update anyway.
- The number of partitions to replace is bounded.

When `merge` wins:

- Updates are sparse (a few rows in many partitions).
- Late-arriving data lands in many old partitions unpredictably.
- The `unique_key` is more granular than partition.

In practice, `insert_overwrite` is the right default for most BigQuery incrementals.

## Dynamic partitions

Generate the partition list dynamically:

```sql
{% set partitions_to_replace = [
    "date_sub(current_date, interval 1 day)",
    "current_date"
] %}

{{ config(
    materialized='incremental',
    incremental_strategy='insert_overwrite',
    partition_by={'field': 'event_date', 'data_type': 'date'},
    partitions=partitions_to_replace
) }}
```

The `partitions` config can be a Python list (resolved at compile time) or a dbt macro that returns a list (resolved by querying the warehouse).

## `require_partition_filter` interaction

If the target table has `require_partition_filter=true`, the incremental block must include a partition predicate. dbt's `merge` strategy respects this; you must do so explicitly:

```sql
{% if is_incremental() %}
where event_date >= date_sub(current_date, interval 3 day)
{% endif %}
```

Without the predicate, the `MERGE` fails with a partition-filter error.

## Clustering for incremental targets

Cluster on `unique_key` to speed up `MERGE`:

```sql
{{ config(
    partition_by={'field': 'event_date', 'data_type': 'date'},
    cluster_by=['user_id', 'order_id']
) }}
```

BigQuery prunes file scans within partitions based on clustering — significant speedup on large partitions.

## merge_update_columns / merge_exclude_columns

Same semantics as Snowflake. Restrict which columns the `MERGE` updates:

```sql
{{ config(
    merge_update_columns=['amount_usd', 'order_status']
) }}
```

## microbatch

Supported. The framework manages partition selection — you don't write `is_incremental()` blocks.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='microbatch',
    event_time='event_at',
    batch_size='day',
    lookback=2,
    begin='2024-01-01',
    partition_by={'field': 'event_at', 'data_type': 'timestamp', 'granularity': 'day'}
) }}
```

Microbatch + partition_by aligned on the same column is the optimal pattern: each batch overwrites exactly one partition.

## Common gotchas

1. **Unpartitioned incremental target.** Every `MERGE` scans the whole table. Catastrophic on big tables.
2. **`MERGE` on a `require_partition_filter` table without the predicate.** Query fails.
3. **Stale partition list with `insert_overwrite`.** If the partition list doesn't include all partitions with new data, you lose rows. Use a generous window or compute dynamically.
4. **`merge_update_columns` excluding the partition column.** Causes errors if rows move partitions.
5. **Slot exhaustion on large `MERGE`s.** Use `priority: batch` for incrementals that don't need immediate latency.
