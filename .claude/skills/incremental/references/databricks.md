# Databricks Incremental Models

Databricks's incremental performance is shaped by Delta Lake features: deletion vectors, liquid clustering, and `MERGE` optimizations. With them enabled, incrementals scale to billions of rows; without them, they don't.

## Default strategy: merge

```sql
{{ config(
    materialized='incremental',
    file_format='delta',
    incremental_strategy='merge',
    unique_key='order_id',
    on_schema_change='append_new_columns',
    liquid_clustered_by=['order_date'],
    tblproperties={
      'delta.enableDeletionVectors': 'true',
      'delta.autoOptimize.optimizeWrite': 'true'
    }
) }}
```

## Deletion vectors — the killer feature

Deletion vectors (DBR 14.0+) make `MERGE` an order of magnitude faster on large tables:

- Without DVs: `MERGE` rewrites entire data files containing modified rows.
- With DVs: `MERGE` writes a small bitmap of deleted rows; new rows go to new files.

Enable on every incremental Delta table:

```yaml
tblproperties:
  delta.enableDeletionVectors: 'true'
```

DVs accumulate over time. Periodic `OPTIMIZE` reclaims them.

## insert_overwrite

For partition-aligned updates:

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='insert_overwrite',
    partition_by='event_date'
) }}

select * from {{ ref('stg_events') }}
{% if is_incremental() %}
where event_date >= date_sub(current_date(), 1)
{% endif %}
```

Replaces matching partitions atomically. Fast for partition-by-partition deliveries.

## append

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='append'
) }}
```

For immutable event-style data.

## merge_update_columns / merge_exclude_columns

```sql
{{ config(
    merge_update_columns=['amount_usd', 'updated_at']
) }}
```

Restricts which columns the `MERGE` updates.

## Liquid clustering for incremental targets

Liquid clustering replaces partition + Z-order in modern Databricks. Cluster on the column that drives most filters and the `unique_key`:

```sql
{{ config(
    materialized='incremental',
    file_format='delta',
    liquid_clustered_by=['order_date', 'customer_id']
) }}
```

Liquid clustering adapts as data evolves — no manual `OPTIMIZE ZORDER BY` needed.

For tables already on Z-order, migrate at your next major refactor:

```sql
ALTER TABLE my_table CLUSTER BY (order_date, customer_id);
```

## microbatch

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='microbatch',
    event_time='event_at',
    batch_size='day',
    lookback=2,
    begin='2024-01-01',
    file_format='delta'
) }}
```

Combine with partitioning on the same column for fastest replays.

## File compaction

Without auto-optimize, Delta tables accumulate small files. Periodic `OPTIMIZE` is essential:

```sql
OPTIMIZE my_project.fct_orders;
```

For tables not using liquid clustering, run weekly. Liquid-clustered tables auto-optimize.

Deletion vectors should also be physically reclaimed periodically:

```sql
OPTIMIZE my_table FULL;
```

`FULL` rewrites all files, applying deletion vectors physically. Schedule monthly on heavily-updated tables.

## Schema evolution on Delta

`on_schema_change='append_new_columns'` works as expected. Set Delta property for safety:

```yaml
tblproperties:
  delta.columnMapping.mode: 'name'        # allows column renames without rewrite
  delta.minReaderVersion: '2'
  delta.minWriterVersion: '5'
```

## Common gotchas

1. **Deletion vectors disabled.** `MERGE` on big tables rewrites entire files. Always enable.
2. **No `OPTIMIZE` schedule.** Files accumulate; queries slow over time.
3. **Photon disabled.** Confirm in cluster/SQL warehouse settings.
4. **Mixing Delta and non-Delta tables in one project.** Standardize on Delta.
5. **`file_format='parquet'` accidentally inherited.** Always set Delta as the project default.
6. **Auto-compact disabled with high write frequency.** Small files multiply rapidly.
