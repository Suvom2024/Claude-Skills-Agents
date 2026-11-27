---
name: performance-cost
description: >
  Tune dbt model performance and warehouse cost — clustering, partitioning, warehouse sizing, materialization
  choices, and adapter-specific optimizations on Snowflake, BigQuery, Databricks, and Postgres/Redshift. Use when
  the user asks "why is this model slow?", "how do I cut warehouse cost?", "tune this query", "add clustering",
  "should I increase warehouse size?", or is reviewing a query plan.
metadata:
  version: "0.1.0"
---

# Tune dbt Performance and Cost

Performance work is empirical. Don't guess — measure first, change one variable, measure again. The single most common mistake is "let me tweak this and see" without baseline numbers. The second most common mistake is treating runtime and cost as the same thing; they're correlated but not identical.

## The diagnosis order

When a model or run is slow or expensive:

1. **Identify the offender.** Use `target/run_results.json` to find the longest-running models. Don't tune the wrong query.
2. **Read the query plan.** Every adapter has a way to see one. Look for the largest scans and the longest joins.
3. **Check the materialization.** Wrong choice is the #1 cause of slow runs (a `view` queried by ten dashboards, an `incremental` doing full scans because of a bad filter).
4. **Check partitioning / clustering.** The warehouse can't prune what it doesn't know to prune.
5. **Check warehouse size / slot allocation.** Sometimes the right answer is just more compute, not query rewrites.
6. **Check filters and joins.** Cardinality blowups happen here.
7. **Re-measure.** Always.

## Adapter-agnostic tuning

### Materialization choices

- A `view` queried 50 times per day is recomputed 50 times per day. Move to `table`.
- A `table` rebuilt fully every hour on a 1-billion-row source is wasteful. Move to `incremental`.
- An `incremental` rebuilt every hour but the source updates daily is wasteful. Schedule less often.
- An `ephemeral` referenced by 10 models recompiles into 10 SQL statements. Move to `view` or `table`.

See the `materializations` skill for the full decision tree.

### Filter early, project narrowly

```sql
-- Wrong: pull everything, filter at the end
with all_data as (
    select * from {{ ref('stg_events') }}
),
filtered as (
    select * from all_data where event_at > '2024-01-01'
)

-- Right: filter at the source
with recent_events as (
    select event_id, user_id, event_at, event_type
    from {{ ref('stg_events') }}
    where event_at > '2024-01-01'
)
```

The warehouse will sometimes push the filter down automatically. Don't rely on it.

### Avoid `select *` in marts

Listing only needed columns lets the warehouse skip column reads on columnar storage (Snowflake, BigQuery, Databricks). On a wide table this can be 10x.

### Reduce join cardinality

A `left join` on a column with duplicates fans out rows. Pre-aggregate the right-hand side:

```sql
-- Wrong
select o.*, oi.quantity from orders o left join order_items oi on oi.order_id = o.order_id

-- Right (if you wanted total quantity per order)
with order_quantity as (
    select order_id, sum(quantity) as total_quantity
    from order_items
    group by order_id
)
select o.*, oq.total_quantity from orders o left join order_quantity oq on oq.order_id = o.order_id
```

### Use approximate functions when exactness isn't required

`approx_count_distinct(...)` is 10–100x faster than `count(distinct ...)` and accurate to within 1–2%. Use it for dashboards; use exact for compliance reporting.

### Aggregate before joining

If you'll group at the end, group earlier when possible. A 100M-row → 10M-row aggregation makes the subsequent join 10x cheaper.

### Pre-cluster / pre-sort once, then exploit it

Sort or cluster the table on the columns you'll filter or join by repeatedly. The warehouse won't re-sort on every query, so the upfront cost amortizes.

## Snowflake

See `references/snowflake.md` for full detail. Headlines:

- **Warehouse size is a slider.** XS to 6XL. Doubling size halves runtime *and* doubles cost per minute, so it's roughly cost-neutral for purely compute-bound queries — but you pay full per-second cost while idle. Use auto-suspend aggressively.
- **Clustering keys** matter on tables over ~1TB or with selective filters that aren't on the natural insert order. Cluster by the columns most often used in `where` and `join`.
- **Result cache** is free; the warehouse cache (data cache) is bound to a specific warehouse. Spreading work across many small warehouses misses cache hits.
- **Query profile** is in the Snowflake UI, accessible via the query ID in `target/run_results.json`. Read it for every slow query.
- **Dynamic tables** can replace incremental for some workloads but have their own cost model — measure both.

## BigQuery

See `references/bigquery.md`. Headlines:

- **Slot reservations** vs on-demand pricing. On-demand is per-byte-scanned; reserved is per-slot-hour. Heavy users almost always come out ahead with reserved capacity.
- **Partitioning** is essential. Partition by the date column you filter on. Without partitioning, every query scans the whole table.
- **Clustering** is secondary, on top of partitioning. Cluster by columns used in `where` and `join` after partition.
- **Materialized views** are very fast for simple aggregations; restrictions on supported SQL are real.
- **Slot consumption** appears in `INFORMATION_SCHEMA.JOBS_BY_PROJECT`. Use it to find the most expensive queries.

## Databricks

See `references/databricks.md`. Headlines:

- **Photon** is Databricks's vectorized engine. Confirm it's enabled — without it, you're leaving 2–5x performance on the table.
- **Liquid clustering** (newer) replaces Z-order in most cases and adapts as the data evolves. Use on Delta tables that grow.
- **File compaction** matters. Many small files = many tasks = slow. Run `OPTIMIZE` periodically.
- **Deletion vectors** make `MERGE` faster on large incremental tables; ensure they're enabled.
- **Unity Catalog** has its own metadata cost — test the catalog access pattern under load.

## Postgres / Redshift

See `references/postgres-redshift.md`. Headlines:

- **Postgres**: indexes are everything. Without an index on the filter column, you get a sequential scan. Use `EXPLAIN ANALYZE`.
- **Postgres `vacuum` and `analyze`** drift cost behavior. Schedule autovacuum aggressively for write-heavy tables.
- **Redshift `distkey` / `sortkey`** are the equivalent of partition + clustering. Get them right; changing them is expensive.
- **Redshift `vacuum`** is also essential after large updates/deletes. Otherwise the table becomes mostly tombstones.
- **Both are not designed for the same scale as the cloud warehouses.** Beyond a few terabytes, you may be fighting the platform.

## Cost attribution

Knowing *what* costs money is half the battle. Patterns:

- **Tag dbt runs** so warehouse usage attributes to specific projects/models. On Snowflake, query tags via `pre-hook: "alter session set query_tag = 'dbt:fct_orders'"`. On BigQuery, set labels in the connection.
- **Track `target/run_results.json` across runs.** A model whose runtime grew 5x last week is a regression worth investigating.
- **Use the warehouse cost dashboard.** Snowflake's `account_usage`, BigQuery's `INFORMATION_SCHEMA.JOBS_BY_*`, Databricks's billing tables, Postgres `pg_stat_statements`.
- **Build a "top 10 expensive models" report** as a recurring artifact (see the `data:build-dashboard` skill if available).

## When the model isn't the problem

Sometimes the bottleneck isn't the dbt model:

- **Source freshness lag** delays the entire run.
- **Sequential CI** runs models one at a time. Use `--threads` and parallelism.
- **Network latency to the warehouse** matters if the runner is in a different region.
- **Manifest size** — projects with thousands of models spend serious time parsing. State-aware CI (`state:modified+`) is the answer.
- **Cold-start overhead** on small warehouses. Sometimes a slightly bigger warehouse warm-starts faster than a small one cold-starts.

## What to measure

For every tuning change, capture before/after on:

1. Wall-clock runtime of the model.
2. Bytes scanned (BigQuery), credits/seconds consumed (Snowflake), DBU (Databricks), pages read (Postgres).
3. Total run cost as estimated by the warehouse's cost view.
4. Query plan cost estimate (if the adapter exposes one).

A change that improves runtime but not cost (or vice versa) is interesting and may still be the right call — but be explicit about what you're optimizing.

## Additional resources

- `references/snowflake.md` — clustering, warehouse sizing, dynamic tables, query profile reading.
- `references/bigquery.md` — partitioning, clustering, slot management, MV constraints.
- `references/databricks.md` — Delta, photon, liquid clustering, file compaction.
- `references/postgres-redshift.md` — indexing, vacuum, distkey/sortkey, sort key choice.
- `references/measurement.md` — building before/after measurement workflows that survive multiple PRs.
