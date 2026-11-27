# Snowflake Performance and Cost Tuning

The Snowflake cost knobs are: warehouse size, auto-suspend, clustering, materialization, and query design. Most projects have low-hanging fruit in the first two. Don't optimize the SQL until you've optimized the warehouse layer.

## Warehouse sizing

Snowflake warehouses come in T-shirt sizes (XS through 6XL). Each step doubles compute and doubles cost-per-second. **Doubling the warehouse halves the runtime** for compute-bound queries, so it's roughly cost-neutral — but you pay full rate while idle.

The right size for dbt is usually **the smallest size that doesn't queue**. Watch the query queue depth in the Snowflake UI. If queries queue, scale up. If not, scale down.

For most analytics projects:

- **Dev**: XS, auto-suspend at 60s.
- **CI**: XS, auto-suspend at 60s.
- **Prod**: S–M, auto-suspend at 60–300s.

Bigger warehouses make sense for projects with thousands of models or extreme concurrency. They are not a substitute for query tuning.

### Multi-warehouse strategy

For very large projects, split workloads:

- A small warehouse for staging and intermediate (lots of small queries).
- A larger warehouse for marts (fewer, heavier queries).
- A separate warehouse for incremental models with high concurrency.

Don't go overboard — three warehouses is enough. More fragmentation means cache misses across warehouses.

```yaml
# dbt_project.yml
models:
  my_project:
    staging:
      +snowflake_warehouse: TRANSFORMING_XS
    intermediate:
      +snowflake_warehouse: TRANSFORMING_XS
    marts:
      +snowflake_warehouse: TRANSFORMING_S
```

## Clustering

Cluster a table by the columns you filter or join on most often. Without clustering, Snowflake scans all micro-partitions; with clustering, it scans only the relevant ones.

```sql
{{ config(
    materialized='table',
    cluster_by=['order_date', 'customer_id']
) }}
```

When clustering pays off:

- **Tables over ~1TB**. Smaller tables don't benefit much.
- **Tables filtered on a column that's not the natural insert order**. (Insert-time clustering is implicit; explicit clustering matters when filters don't align.)
- **Tables joined to other tables on a common column**.

When clustering doesn't pay off:

- Small tables.
- Tables filtered by row count (`limit 100` doesn't benefit from clustering).
- Tables where every column is filtered roughly equally — clustering only optimizes one or two columns.

### Maintenance cost

Clustering has an ongoing cost — Snowflake's automatic clustering re-sorts the table as it changes. For incremental models, this is usually fine. For tables with heavy churn (lots of updates and deletes), the cost can be significant. Monitor with `SYSTEM$CLUSTERING_INFORMATION`.

## Auto-suspend and warehouse warmup

The trade-off: longer auto-suspend = warmer cache, higher idle cost. Shorter auto-suspend = colder cache, lower idle cost.

For dbt:

- **Hourly runs**: auto-suspend 5–15 min. The warehouse stays warm between runs.
- **Daily runs**: auto-suspend 60s. Cold start each night is fine.
- **Continuous workloads**: auto-suspend 1–5 min. Keep it warm.

The cache hit rate matters: a warm cache can be 5–10x faster on the second query. Watch `QUERY_HISTORY.PERCENTAGE_SCANNED_FROM_CACHE`.

## Dynamic tables

Dynamic tables are continuously refreshed by Snowflake on a target lag. They're a powerful alternative to incremental models, but the cost model is different:

- Incremental: pay per dbt run.
- Dynamic table: pay continuously based on `target_lag` and source change rate.

Use dynamic tables when:

- You need sub-15-minute freshness.
- The source change rate is steady (not bursty).
- You can tolerate the warehouse being on most of the time.

Avoid dynamic tables when:

- Source is bursty — re-evaluation on every burst is expensive.
- Sub-minute freshness is needed for one query but not the rest.
- You need fine-grained control over refresh timing.

```sql
{{ config(
    materialized='dynamic_table',
    target_lag='5 minutes',
    snowflake_warehouse='analytics_xs'
) }}
```

Set `snowflake_warehouse` explicitly. The default warehouse can be the wrong choice for a dynamic table.

## Reading the query profile

Every Snowflake query has a profile: `query_id` → Snowflake UI → "Profile" tab. Read it for every slow query.

Look for:

- **Large `TableScan` operators** without `partition pruning`. Add clustering or rewrite filters.
- **Spilling** to local or remote disk. The warehouse is too small or the query is doing too much. Either scale up or rewrite.
- **High `EXTERNAL_FUNCTION` time**. UDFs are expensive; minimize calls.
- **`RESULT_SET_CACHE` hits**. The query is being served from cache — it's fast but the underlying expense is the cached run.

## Cost attribution

Tag every dbt run with a query tag:

```yaml
# profiles.yml
query_tag: "dbt:{{ env_var('USER', 'unknown') }}:{{ env_var('GIT_COMMIT', 'local') }}"
```

Or per-model:

```sql
{{ config(
    pre_hook="alter session set query_tag = 'dbt:{{ this.name }}'"
) }}
```

Then query `SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY`:

```sql
select
    regexp_substr(query_tag, 'dbt:[^:]+', 1, 1, 'e') as model_name,
    sum(credits_used_cloud_services) as cloud_services_credits,
    sum(execution_time) / 1000 / 60 as minutes,
    count(*) as query_count
from snowflake.account_usage.query_history
where start_time >= dateadd('day', -7, current_timestamp)
  and query_tag like 'dbt:%'
group by 1
order by minutes desc
```

This tells you which models cost the most. Optimize from the top.

## Search optimization service

For point-lookup queries on large tables (BI tools doing `where order_id = '...'` lookups), enable search optimization:

```sql
alter table fct_orders add search optimization on equality(order_id);
```

Cost: storage for an index-like structure. Benefit: 10–100x faster lookups. Use only when you have observed slow point queries.

## Common cost mistakes

1. **Letting the warehouse run idle.** A warehouse with auto-suspend disabled or set very high consumes credits even when nothing is running.
2. **One giant warehouse for everything.** Big warehouses run small queries inefficiently. Right-size by workload.
3. **Materializing as `table` what should be `view`.** Storage cost + recompute cost on every run.
4. **Full refresh on incremental models in production**. Schedule full refresh on a slow cadence (weekly), not every dbt run.
5. **`select *` in marts.** Columnar storage means projecting only needed columns saves real I/O.
6. **Re-clustering volatile tables.** Clustering on a column that's frequently updated triggers ongoing reclustering work.

## Checklist before shipping a slow model

- [ ] Read the query profile.
- [ ] Confirm the materialization is right (view, table, incremental).
- [ ] Check if clustering would help.
- [ ] Filter early; project only needed columns.
- [ ] Pre-aggregate before joining where possible.
- [ ] Confirm warehouse size matches the workload.
- [ ] Tag the query for cost attribution.
- [ ] Re-measure after every change.
