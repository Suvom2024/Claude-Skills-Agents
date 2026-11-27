# BigQuery Performance and Cost Tuning

BigQuery's cost model is different from the other warehouses in the plugin: you pay for **bytes scanned** (on-demand pricing) or **slot-hours** (capacity pricing). Tuning is partition-and-cluster-first, then query-shape, then capacity decisions.

## Pricing model choice

| Model | Charged on | Best for |
|---|---|---|
| On-demand | Bytes processed per query | Small/sporadic projects, dev/test |
| Editions (Standard/Enterprise/Enterprise+) | Slot-hours | Production analytics workloads |

Most production dbt projects past low single-digit TB/day come out ahead with capacity-based pricing. Run both models for a week if you're unsure.

The dbt project doesn't need to know which model you're using — but performance tuning emphases differ. On-demand: minimize bytes scanned. Capacity: minimize slot consumption.

## Partitioning

Partition every table over ~10GB by a date column. Without partitioning, every query scans the whole table. With partitioning, queries that include a date filter scan only the relevant partitions.

```sql
{{ config(
    materialized='table',
    partition_by={
      'field': 'event_date',
      'data_type': 'date',
      'granularity': 'day'
    }
) }}
```

Choose the granularity by the typical query pattern:

- **Daily** — almost always the right choice for facts.
- **Monthly** — for very large historical tables (>1B rows) where day-level partitions create too many small files.
- **Hourly** — only for true real-time use cases. Most projects don't need this.

### `require_partition_filter`

A high-leverage setting: BigQuery refuses to run queries against the table without a partition filter.

```sql
{{ config(
    partition_by={...},
    require_partition_filter=true
) }}
```

This prevents accidental full-table scans by careless queries — including the BI tool that someone wired up to "explore the data" without a date filter. Set it on every partitioned mart.

### Partition expiration

Tables that hold rolling-window data (e.g., last 90 days of events) can use partition expiration:

```sql
{{ config(
    partition_by={
      'field': 'event_date',
      'data_type': 'date',
      'granularity': 'day'
    },
    partition_expiration_days=90
) }}
```

Old partitions are auto-deleted. Saves storage cost without writing maintenance jobs.

## Clustering

Clustering is the second layer, on top of partitioning. Cluster by columns frequently used in `where` and `join` predicates.

```sql
{{ config(
    partition_by={...},
    cluster_by=['user_id', 'product_id']
) }}
```

BigQuery uses up to 4 clustering columns; ordering matters (most-filtered first). Don't overdo it — clustering on many columns dilutes the benefit.

When clustering helps most:

- Tables where partition alone doesn't narrow enough.
- Joins on a common column with the joined table also clustered on that column.
- Aggregations grouped by a clustered column.

## Materialized views

BigQuery materialized views are a powerful tool for simple aggregations. They auto-refresh as underlying data changes, queries against them benefit from pre-aggregation, and they integrate transparently with queries that hit the base table.

```sql
{{ config(
    materialized='materialized_view'
) }}

select date_trunc(event_at, day) as event_date,
       user_id,
       count(*) as event_count
from {{ ref('stg_events') }}
group by 1, 2
```

Restrictions to know:

- No outer joins.
- Limited window functions.
- Restricted aggregations (some are supported, some not).
- Source must be a single base table or limited joins (varies by feature flag).

When the SQL fits, MVs are excellent. When they don't, you'll get a confusing error.

## Slot management

For capacity-based pricing, slot allocation is the cost lever:

- **Reservations** allocate slots to projects or assignments.
- **Workload management** routes queries to reservations.
- **Auto-scaling** adjusts slot count based on queue depth.

For dbt:

- A dedicated reservation for dbt work prevents BI users from being starved during a heavy run.
- Use `priority: batch` for CI to allow queueing without failure.
- Use `priority: interactive` for production.

## Query design

### Filter on partition columns first

```sql
-- Wrong: filter on a non-partition column first
select ... from events where user_id = 123 and event_date >= '2024-01-01'

-- Right: BigQuery's planner usually does the right thing, but explicit ordering doesn't hurt
select ... from events where event_date >= '2024-01-01' and user_id = 123
```

### Avoid `select *`

BigQuery is columnar; `select *` reads every column. On a wide table, this can be 10x more expensive than projecting just the columns you need. Always list explicitly in marts.

### `LIMIT` doesn't reduce bytes scanned

```sql
select * from events limit 10
```

Still reads the full partition. Add a partition filter.

### Use `APPROX_*` functions for dashboards

`APPROX_COUNT_DISTINCT(user_id)` is an order of magnitude cheaper than `COUNT(DISTINCT user_id)` and accurate to ~1%. Use it for dashboards; use exact for compliance.

### Don't `UNION` partitioned tables

```sql
-- Wrong: BigQuery scans both partitioned tables fully
select * from events_2024 union all select * from events_2025
```

Use a single partitioned table instead, partitioned by year if you need that grain.

## Reading query plans

BigQuery's query plan is in the UI under "Execution details". Look for:

- **Slot time** vs wall-clock time. High slot time = expensive. High wall-clock with low slot time = waiting for resources.
- **Bytes shuffled**. Joins that shuffle huge volumes need rethinking.
- **`Repartition` operators**. Common on large joins; sometimes reducing skew with `DISTINCT` first helps.

## Cost attribution

Set labels on the connection or per-model:

```yaml
- type: bigquery
  labels:
    team: analytics
    env: prod
```

Per-model labels via `labels` config:

```sql
{{ config(
    labels={'model': this.name, 'team': 'analytics'}
) }}
```

Query `INFORMATION_SCHEMA.JOBS_BY_PROJECT` to find expensive queries:

```sql
select
    user_email,
    job_id,
    total_bytes_processed / pow(1024, 4) as tb_processed,
    total_slot_ms / 1000 / 3600 as slot_hours,
    creation_time
from `region-us`.INFORMATION_SCHEMA.JOBS_BY_PROJECT
where creation_time >= timestamp_sub(current_timestamp(), interval 7 day)
order by tb_processed desc
limit 100
```

## Common cost mistakes

1. **Unpartitioned large tables.** Every query scans everything. Catastrophic on on-demand pricing.
2. **`require_partition_filter=false`.** Eventually some user runs `select * from fct_orders` and racks up a four-figure bill.
3. **Over-clustering.** Five clustering columns rarely beats two.
4. **Materialized views for queries that don't qualify.** Silent failure to incrementally maintain → MV gets rebuilt fully on every refresh.
5. **`SELECT *` in marts.** Multiplies cost on wide tables.
6. **Storing huge intermediate tables permanently.** BigQuery storage is cheap but not free. Partition expiration on temp tables.

## Checklist before shipping a slow or expensive model

- [ ] Partitioned on the date column most often filtered.
- [ ] `require_partition_filter=true` if it's a mart.
- [ ] Clustered on the next-most-filtered columns.
- [ ] No `select *`.
- [ ] No multi-billion-row scans without a partition filter.
- [ ] Approximate functions for dashboards where applicable.
- [ ] Labels set for cost attribution.
- [ ] Partition expiration set if data has a rolling window.
