# Postgres and Redshift Incremental Models

The platforms diverge enough that incremental design differs significantly.

## Postgres

### Default strategy: delete+insert

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='delete+insert',
    indexes=[
      {'columns': ['order_id'], 'unique': true},
      {'columns': ['order_date'], 'type': 'brin'}
    ]
) }}
```

`delete+insert` flow:

1. Insert the new batch into a temp table.
2. Delete rows from the target where `unique_key` matches the temp table.
3. Insert the temp rows into the target.
4. Vacuum-eligible space is reclaimed at next vacuum.

Essential: index `unique_key` on the target. Without it, the delete is a sequential scan.

### merge (Postgres 15+)

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge'
) }}
```

Available on Postgres 15+. Equivalent to `delete+insert` in semantics, often slightly faster for large batches.

### append

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='append'
) }}
```

For event-style data.

### Vacuum after incremental updates

Frequent updates on Postgres tables produce dead tuples. Add to the model config:

```yaml
+post-hook:
  - "vacuum analyze {{ this }}"
```

For large tables, this is heavy. Better: tune autovacuum aggressively on hot tables.

```sql
ALTER TABLE my_project.fct_orders SET (
  autovacuum_vacuum_scale_factor = 0.05,
  autovacuum_analyze_scale_factor = 0.05
);
```

### microbatch

Supported on Postgres 15+. Same syntax as other adapters.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='microbatch',
    event_time='event_at',
    batch_size='day',
    lookback=2
) }}
```

## Redshift

### Default strategy: append

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='append',
    dist='customer_id',
    sort='order_date'
) }}
```

Pure inserts. Fastest. Use when rows are immutable.

### delete+insert

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='delete+insert',
    dist='customer_id',
    sort='order_date'
) }}
```

The `unique_key` should be covered by the sortkey — Redshift uses zone maps to skip blocks during the delete.

### merge

Supported but expensive on large tables. Avoid unless you've measured.

### Vacuum and analyze

After incremental updates and deletes, Redshift tables accumulate "ghost" rows. Vacuum reclaims space and re-sorts.

```yaml
+post-hook:
  - "analyze {{ this }}"
```

Don't put `vacuum` in a post-hook — it's expensive and locks the table. Schedule it separately, weekly or after large data movements.

`VACUUM SORT ONLY` is a faster variant that re-sorts without reclaiming. Use after `append` runs that drift the sort order.

### Concurrency Scaling

For RA3 nodes, enable Concurrency Scaling on the queue dbt uses. Without it, dbt incrementals can queue behind ad hoc queries.

### microbatch

Supported. Same syntax.

## Materialized views

### Postgres MVs

Manual refresh:

```sql
{{ config(materialized='materialized_view') }}
```

For concurrent refresh (allows reads during refresh — requires unique index):

```sql
{{ config(
    materialized='materialized_view',
    refresh_concurrent=true
) }}
```

### Redshift MVs

On RA3, auto-refresh is supported:

```sql
{{ config(
    materialized='materialized_view',
    auto_refresh=true,
    backup=false
) }}
```

## Common gotchas

### Postgres

1. **Missing index on `unique_key`.** `delete+insert` becomes O(n) per delete batch.
2. **Missed `analyze` after incremental.** Stale stats; bad query plans.
3. **Bloat from missing vacuum.** Tables grow without releasing space.
4. **`merge` on Postgres < 15.** Falls back silently — confirm version.
5. **High autovacuum cost on tiny tables.** Tune scale factors per-table.

### Redshift

1. **Wrong `dist` or `sort` key.** Hard to fix without a full reload.
2. **No vacuum after large deletes.** Queries scan tombstones.
3. **`merge` on a billion-row table.** Slow. Use `delete+insert` with a sortkey-aligned unique key.
4. **WLM with insufficient slot allocation.** dbt incrementals queue.
5. **`backup=true` on every model.** Storage cost. Set `backup=false` on derived tables.
