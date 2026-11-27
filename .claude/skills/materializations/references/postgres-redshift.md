# Postgres and Redshift Materializations

Postgres and Redshift share the materialization names but the underlying storage is different. Tune them separately.

## Postgres

### view, table, ephemeral

Standard. No surprises.

```sql
{{ config(materialized='table', indexes=[
  {'columns': ['order_id'], 'unique': true}
]) }}
```

The `indexes` config creates indexes after the table is built. Always index the primary key and any foreign keys queried.

### incremental

Default strategies on Postgres:

- `incremental_strategy='delete+insert'` (default) — deletes rows matching `unique_key`, then inserts the batch.
- `incremental_strategy='merge'` (Postgres 15+) — uses `MERGE INTO`.
- `incremental_strategy='append'` — pure insert.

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

The `BRIN` index is excellent for time-series fact tables — tiny storage, good range-filter performance.

### materialized_view

Postgres MVs are refreshable, not auto-refreshing. dbt builds them with `CREATE MATERIALIZED VIEW` and refreshes on subsequent runs.

```sql
{{ config(
    materialized='materialized_view',
    on_configuration_change='apply'
) }}
```

For concurrent refresh (allowing reads during refresh):

```sql
{{ config(materialized='materialized_view', refresh_concurrent=true) }}
```

Concurrent refresh requires a unique index on the MV.

## Redshift

### view, table, ephemeral

```sql
{{ config(
    materialized='table',
    dist='customer_id',
    sort='order_date',
    sortstyle='compound'
) }}
```

`dist` (distribution key) and `sort` (sort key) are essential. Choose at table creation; change requires a full reload.

| `dist` value | Use for |
|---|---|
| `<column>` | Colocate joins. The most-joined column. |
| `'all'` | Replicate to every node. Small dimension tables. |
| `'even'` | Round-robin. When no good join key exists. |
| `'auto'` | RA3 only — let Redshift decide. Often the right default for new tables. |

| `sort` strategy | When to use |
|---|---|
| `compound` | One-column filters (most common). |
| `interleaved` | Multi-dimensional filters. Rare. Maintenance is heavy. |

### incremental

Default strategies on Redshift:

- `incremental_strategy='append'` — fastest, pure insert.
- `incremental_strategy='delete+insert'` — upsert via delete-then-insert.
- `incremental_strategy='merge'` — supported but expensive on large tables.

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='delete+insert',
    dist='customer_id',
    sort='order_date'
) }}
```

For `delete+insert` performance: ensure `unique_key` is covered by the sortkey (Redshift can prune blocks during the delete).

### materialized_view

Redshift MVs on RA3 nodes auto-refresh. On legacy nodes, they require manual refresh.

```sql
{{ config(
    materialized='materialized_view',
    auto_refresh=true,
    backup=false
) }}
```

`auto_refresh=true` enables Redshift's automatic refresh service.

## Postgres-specific config flags

| Flag | What it does |
|---|---|
| `indexes` | List of indexes to create after table build. |
| `unlogged` | Use `CREATE UNLOGGED TABLE` — faster writes, lost on crash. Not for production. |
| `tablespace` | Place the table on a specific tablespace. |

## Redshift-specific config flags

| Flag | What it does |
|---|---|
| `dist` | Distribution key. |
| `sort` | Sort key. |
| `sortstyle` | `compound` or `interleaved`. |
| `backup` | Whether snapshots include this table. |
| `auto_refresh` | For MVs on RA3. |

## Common gotchas

### Postgres

1. **Missing indexes on filter columns.** Sequential scans destroy performance.
2. **Stale stats.** Run `ANALYZE` in a post-hook or schedule it.
3. **Bloat from missing vacuum.** Tables grow without releasing space.
4. **`merge` on Postgres < 15.** Falls back to `delete+insert` silently — confirm version.

### Redshift

1. **Wrong `dist` key.** Cross-node shuffles dominate query time. Hard to fix without reload.
2. **No `vacuum` after large deletes.** Tables become tombstone-heavy.
3. **`merge` on a giant table.** Slow. `delete+insert` with a sortkey-aligned `unique_key` is usually faster.
4. **Concurrency Scaling disabled.** Queries queue during bursts.
5. **Manual WLM with the wrong slot allocation.** dbt queries starved by other workloads.
