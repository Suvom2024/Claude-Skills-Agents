# Databricks Performance and Cost Tuning

Databricks performance is shaped by four things: file format (Delta), file layout (clustering and compaction), compute (serverless vs cluster, photon), and query design. Get the first three right and most queries are fast by default.

## File format: always Delta

For dbt projects on Databricks, the answer is Delta. Set the default in `dbt_project.yml`:

```yaml
models:
  my_project:
    +file_format: delta
```

Delta gives you ACID transactions, schema evolution, time travel, deletion vectors, and efficient `MERGE`. Other formats (Parquet, Iceberg-via-Delta-UniForm) are situational; default to Delta.

## Photon

Databricks's vectorized query engine. On serverless SQL warehouses it's enabled by default. Confirm in cluster settings if you're using all-purpose clusters.

Without Photon, queries are 2–5x slower for the same cost. Don't deploy without it unless you have a specific reason.

## Clustering: liquid vs Z-order vs partition

For tables on Databricks Runtime 13.3+ with Delta:

- **Liquid clustering** is the new default. Adapts as data evolves; works with `MERGE`; no manual `OPTIMIZE` runs required.
- **Z-order** is the previous-generation approach. Still works, but requires periodic `OPTIMIZE table ZORDER BY (col)` to maintain. Migrate to liquid where possible.
- **Hive-style partitioning** is rarely needed. Use only for very large tables (>10TB) or when partition pruning is essential for compatibility with external systems.

```sql
{{ config(
    materialized='table',
    file_format='delta',
    liquid_clustered_by=['order_date', 'customer_id']
) }}
```

Liquid clustering supports up to 4 columns. Order by query-frequency: the most-filtered column first.

### When to use partition

Use Hive-style partitioning when:

- Compatibility with non-Databricks readers requires it (very rare for modern setups).
- The table is so large that file listing time dominates (>10TB).
- A single column overwhelmingly drives query patterns and you want hard physical separation.

For everything else, liquid wins.

## File compaction

Delta tables accumulate small files over time, especially with high-frequency `MERGE` operations. Small files = many tasks = slow scans.

For tables not using liquid clustering, run `OPTIMIZE` periodically:

```sql
OPTIMIZE my_table;
```

Schedule weekly or monthly via a Databricks job. Liquid-clustered tables auto-compact, so this is unnecessary.

For tables with frequent updates or deletes:

- Enable **deletion vectors**: `ALTER TABLE my_table SET TBLPROPERTIES ('delta.enableDeletionVectors' = 'true');`. `MERGE` writes a deletion vector instead of rewriting files. Big win on incremental updates.
- Run `VACUUM` to reclaim space from old file versions: `VACUUM my_table RETAIN 168 HOURS`.

## Compute: SQL warehouses vs clusters

| Compute type | Use for |
|---|---|
| **Serverless SQL warehouse** | Default. Fast warmup, photon by default, auto-scaling. |
| **Pro SQL warehouse** | When serverless isn't available in your region or for cost reasons in some scenarios. |
| **All-purpose cluster** | Mixed workloads (notebooks + dbt). Slower start. |
| **Job cluster** | Cheapest for batch but adds startup time. |

Default to serverless. The startup latency on non-serverless options is rarely worth the cost difference at typical project scale.

### Auto-stop

For SQL warehouses, set auto-stop to 5–15 minutes for production, 5 minutes for dev. Lower auto-stop = lower idle cost; higher auto-stop = warmer cache.

### Sizing

Databricks SQL warehouse size goes from XS (2X-Small) up to 6XL. Each step doubles compute. Same trade-off as Snowflake: larger = faster + same cost-per-query, larger idle cost.

For dbt:

- **Dev**: 2X-Small, auto-stop 5 min.
- **CI**: 2X-Small, auto-stop 5 min.
- **Prod**: Small or Medium, auto-stop 10–15 min.

## Materialization choices

| Materialization | Behavior on Databricks |
|---|---|
| `view` | Standard view. Recomputed on every query. |
| `table` | Delta table, full rebuild on every dbt run. |
| `incremental` | Delta `MERGE` (default), `INSERT OVERWRITE`, or `APPEND`. |
| `materialized_view` | Available with Unity Catalog; auto-refreshing. |
| `streaming_table` | For continuous ingestion patterns. |
| `ephemeral` | Inlined as CTE. |

For incremental models with high volume, enable deletion vectors and use the default `MERGE` strategy.

```sql
{{ config(
    materialized='incremental',
    file_format='delta',
    incremental_strategy='merge',
    unique_key='order_id',
    on_schema_change='append_new_columns',
    tblproperties={
      'delta.enableDeletionVectors': 'true',
      'delta.autoOptimize.optimizeWrite': 'true'
    }
) }}
```

## Query design

### Predicate pushdown

Databricks pushes most filters into Parquet/Delta scans automatically. The query plan ("EXPLAIN") confirms whether the predicate is pushed.

### Broadcast joins

For joins where one side is small (under ~100MB), use broadcast hints:

```sql
select /*+ BROADCAST(d) */
    f.order_id, f.amount, d.country
from {{ ref('fct_orders') }} f
join {{ ref('dim_countries') }} d using (country_code)
```

Avoids shuffling the large table.

### `EXPLAIN` and the SQL UI

The Databricks SQL UI shows query history with execution time, photon utilization, bytes scanned, and a query plan. Read it for every slow query — same diagnostic discipline as Snowflake's query profile.

### Skew handling

Skewed joins (one key with millions of rows on one side) slow down the whole query. Diagnose via the Spark UI's "skew" indicators. Mitigate with:

- Salting: add a random suffix to skewed keys, deconcentrating them.
- Filtering out the skewed key, joining separately, unioning.
- AQE (adaptive query execution) handles many cases automatically — confirm it's enabled (default on serverless).

## Cost attribution

For Databricks, cost is attributed via cluster tags or the SQL warehouse's billing labels. Set labels per-environment:

```yaml
- type: databricks
  http_path: ...
  custom_user_agent: 'dbt-prod'
```

Query the system tables (`system.billing.usage`) for usage breakdowns:

```sql
select
    workspace_id,
    sku_name,
    sum(usage_quantity) as dbus,
    date_trunc('day', usage_start_time) as day
from system.billing.usage
where usage_start_time >= current_date - interval 7 days
group by 1, 2, 4
order by day desc, dbus desc
```

## Common cost mistakes

1. **Photon disabled.** Confirm it's on. 2–5x performance on the table.
2. **Small files accumulating.** Enable deletion vectors and auto-optimize, or run `OPTIMIZE` periodically.
3. **Default cluster size for dev.** A medium cluster running idle is real cost. Use serverless with aggressive auto-stop.
4. **Hive partitioning when liquid clustering would do.** Liquid is the default for a reason.
5. **`MERGE` without deletion vectors.** Forces full file rewrite on every change.
6. **Cross-region reads.** Storage in one region, compute in another. Slow and expensive.

## Checklist

- [ ] Delta format.
- [ ] Photon enabled.
- [ ] Liquid clustering on the columns most filtered.
- [ ] Deletion vectors enabled for incremental targets.
- [ ] Auto-stop set tightly.
- [ ] Right-sized SQL warehouse.
- [ ] No `select *` in marts.
- [ ] Broadcast hints on small-table joins.
