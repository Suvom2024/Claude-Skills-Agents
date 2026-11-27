# Databricks Materializations

The recommended file format for every dbt materialization on Databricks is Delta. Set the project default in `dbt_project.yml`.

## view

Standard view. Recomputed on every query.

```sql
{{ config(materialized='view') }}
```

## table

Delta table, full rebuild on every `dbt run`.

```sql
{{ config(
    materialized='table',
    file_format='delta',
    liquid_clustered_by=['order_date', 'customer_id'],
    tblproperties={
      'delta.autoOptimize.optimizeWrite': 'true',
      'delta.autoOptimize.autoCompact': 'true'
    }
) }}
```

Liquid clustering replaces Z-order in modern Databricks. Auto-optimize handles file compaction.

For very large tables (>10TB) where partition pruning matters externally, you can still use Hive-style partitioning:

```sql
{{ config(
    materialized='table',
    partition_by='order_date'
) }}
```

But for most workloads, liquid clustering is the better default.

## incremental

Three strategies on Databricks: `merge` (default), `insert_overwrite`, `append`.

### `merge` strategy

```sql
{{ config(
    materialized='incremental',
    file_format='delta',
    incremental_strategy='merge',
    unique_key='order_id',
    on_schema_change='append_new_columns',
    liquid_clustered_by=['order_date'],
    tblproperties={
      'delta.enableDeletionVectors': 'true'
    }
) }}
```

**Deletion vectors** (Databricks Runtime 14.0+) make `MERGE` dramatically faster on large tables — instead of rewriting affected files, Delta writes a deletion vector marking the changed rows. Always enable for incremental targets with frequent updates.

### `insert_overwrite` strategy

For partitioned tables, replaces partitions atomically. Same as BigQuery.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='insert_overwrite',
    partition_by='event_date'
) }}
```

### `append` strategy

Pure insert. Use when rows are immutable.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='append'
) }}
```

## ephemeral

Inlined as a CTE.

## materialized_view (Unity Catalog)

Available on Unity Catalog with serverless SQL warehouses. Auto-refreshing pre-aggregations.

```sql
{{ config(
    materialized='materialized_view'
) }}
```

Restrictions vary; see Databricks's Unity Catalog MV documentation for current SQL support.

## streaming_table (Unity Catalog)

For continuous ingestion patterns where data arrives constantly.

```sql
{{ config(
    materialized='streaming_table'
) }}

select * from stream({{ ref('stg_events_raw') }})
```

Streaming tables read from Delta Live Tables-style streaming sources. Powerful but specific — most analytics workloads don't need them.

## Databricks-specific config flags

| Flag | What it does |
|---|---|
| `file_format` | `delta` (default), `parquet`, `iceberg`. Use Delta. |
| `location_root` | Custom storage location for unmanaged tables. |
| `liquid_clustered_by` | Liquid clustering columns (DBR 13.3+). |
| `partition_by` | Hive-style partition columns. Use sparingly. |
| `tblproperties` | Map of Delta table properties. |
| `merge_exclude_columns` | Columns to skip in `MERGE` updates. |
| `target_lag` | For streaming tables, the freshness target. |

## Key Delta table properties

```yaml
tblproperties:
  delta.autoOptimize.optimizeWrite: 'true'        # write small files into bigger ones
  delta.autoOptimize.autoCompact: 'true'          # compact files automatically
  delta.enableDeletionVectors: 'true'             # faster MERGE on big tables
  delta.tuneFileSizesForRewrites: 'true'          # optimize for MERGE/UPDATE patterns
  delta.dataSkippingNumIndexedCols: '32'          # number of leading columns indexed
```

These are high-leverage. Enable on every Delta table that takes incremental writes.

## Common gotchas

1. **Photon disabled.** Confirm via SQL warehouse settings. 2–5x performance difference.
2. **No deletion vectors on incremental targets.** Forces full file rewrites on `MERGE`.
3. **Hive partitioning on small tables.** Overhead exceeds benefit; use liquid.
4. **Mixing Delta and Parquet in one project.** Confusing and failure-prone. Standardize on Delta.
5. **`OPTIMIZE` not running.** On non-liquid tables, files accumulate. Schedule a periodic `OPTIMIZE` job, or use auto-optimize.
6. **`VACUUM` reclaiming space too aggressively.** Set retention to 168 hours minimum (Delta default) to preserve time travel.
