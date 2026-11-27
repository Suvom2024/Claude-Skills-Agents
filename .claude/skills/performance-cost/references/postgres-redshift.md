# Postgres and Redshift Performance and Cost Tuning

Postgres and Redshift share a SQL surface but have very different performance models. Postgres is row-store; Redshift is columnar. Postgres scales vertically; Redshift scales by node count. Tune them separately.

## Postgres

### Indexes

Indexes are the single most important tuning lever. Without an index on the filter column, queries do sequential scans — fine on small tables, painful on large ones.

In dbt, declare indexes via the model config:

```sql
{{ config(
    materialized='table',
    indexes=[
      {'columns': ['order_id'], 'unique': true},
      {'columns': ['customer_id', 'order_date']},
      {'columns': ['order_date'], 'type': 'brin'}
    ]
) }}
```

Index types:

- **B-tree** (default) — equality and range queries on a column.
- **BRIN** — for columns where data is naturally ordered (like `created_at`). Tiny storage overhead, good for time-series.
- **GIN** — for full-text or JSONB containment queries.
- **Hash** — equality only; rarely a better choice than B-tree.

Multi-column indexes work for queries that filter on the leading columns. `(customer_id, order_date)` helps `where customer_id = X` and `where customer_id = X and order_date >= Y` but not `where order_date >= Y` alone.

### `EXPLAIN ANALYZE`

Read the query plan for every slow query:

```sql
EXPLAIN ANALYZE
SELECT * FROM fct_orders WHERE customer_id = 123;
```

Look for:

- **Seq Scan** on a big table with a filter — missing index.
- **Sort** with high memory use — needs more `work_mem` or a different query shape.
- **Nested Loop** on large tables — should be a Hash Join; statistics are wrong, run `ANALYZE`.
- **Estimated rows** wildly off from **actual rows** — stale statistics.

### Vacuum and analyze

Postgres reclaims dead tuples via `VACUUM` and updates table statistics via `ANALYZE`. For dbt:

```yaml
models:
  my_project:
    +post-hook:
      - "vacuum analyze {{ this }}"
```

This runs after every model build. For very large tables this is overkill — schedule a separate vacuum job instead.

For tables with frequent updates: tune autovacuum aggressiveness:

```sql
ALTER TABLE my_project.fct_orders SET (
  autovacuum_vacuum_scale_factor = 0.05,
  autovacuum_analyze_scale_factor = 0.05
);
```

Lower scale factors = more frequent vacuum = less bloat.

### Connection pooling

Postgres connections are expensive. For dbt with many threads:

- Use **pgbouncer** in front of the database, especially in CI.
- Set `keepalives_idle: 240` in the profile to prevent dropped connections during long compiles.

### When Postgres is the right database

- Small to medium dbt projects (<1TB).
- Mixed-workload databases where dbt is one consumer.
- Local development setups (also see DuckDB as an alternative).

For multi-TB analytics workloads, the cloud warehouses are a better fit.

## Redshift

### Distribution and sort keys

Redshift's equivalent of partition + cluster. Get them right at table creation; changing later requires a full reload.

```sql
{{ config(
    materialized='table',
    dist='customer_id',
    sort='order_date',
    sortstyle='compound'
) }}
```

**`dist` (distribution key)**:

- Pick the column most often used in joins. Colocates rows on the same node, eliminating cross-node shuffles.
- For small tables: `dist='all'` replicates the table to every node — useful for dimensions joined to many facts.
- For unrelated facts: `dist='even'` round-robins rows. Default if no key is specified.

**`sort` (sort key)**:

- Pick the column most often filtered. Equivalent to clustering — Redshift skips blocks that can't satisfy the filter.
- Compound sortkey for one-column filters (most common).
- Interleaved sortkey for multi-dimensional filters; rarely worth the maintenance overhead.

### RA3 vs DC2

RA3 nodes decouple storage from compute. Distribution still matters, but less than on legacy DC2 — the storage layer handles a lot of the heavy lifting.

For new clusters: use RA3. Set `ra3_node: true` in the profile to enable RA3-specific optimizations (mostly around `dist='auto'`).

### Vacuum and analyze on Redshift

Like Postgres, but:

- **`VACUUM`** reclaims space and re-sorts. Schedule weekly or after large deletes.
- **`ANALYZE`** updates stats. Run after big loads.
- **`VACUUM SORT ONLY`** is faster than full vacuum and re-sorts without reclaiming. Use when the table grew but didn't shrink.

```yaml
+post-hook:
  - "analyze {{ this }}"
```

Avoid full `vacuum` in post-hook — it locks the table and can take long for big ones.

### Workload management

Redshift's WLM controls query queues. For dbt:

- Dedicated queue for dbt with appropriate concurrency (typically 5–15).
- Automatic WLM is fine for most workloads; manual WLM gives more control.
- Concurrency Scaling on RA3 — enable on the dbt queue to handle bursts without queueing.

### Compression

Redshift columnar storage compresses by default. The `ENCODE` clause picks the algorithm:

- **AZ64** is the modern default — works for most numeric columns.
- **ZSTD** for long strings.
- **RAW** for sortkey columns (no compression).

dbt can set encodings via post-hooks, but the default `analyze compression` recommendations are usually right. Don't over-tune.

### When Redshift is the right warehouse

- Existing AWS-native data stack.
- Predictable workloads where reserved-capacity pricing makes sense.
- Tight integration with AWS services (Redshift Spectrum for S3, Federated Query for RDS).

For dynamic workloads or smaller projects, Snowflake / BigQuery / Databricks are often easier.

## Common cost mistakes

### Postgres

1. **No indexes on filter columns.** Sequential scans dominate cost.
2. **Stale statistics.** Bad query plans; run `ANALYZE` regularly.
3. **Bloat from missing vacuum.** Tables grow without releasing space.
4. **Too many connections.** Database CPU spent on connection management; use pgbouncer.

### Redshift

1. **Wrong `dist` key.** Cross-node shuffles dominate query time.
2. **Missing `vacuum` after large deletes.** Tables become mostly tombstones.
3. **Skipping `analyze`.** Stale stats; bad plans.
4. **Concurrency Scaling disabled.** Queries queue during bursts.
5. **Manual WLM with the wrong slot allocation.** dbt queries starved by other workloads.

## Checklist (Postgres)

- [ ] Index on every column you filter on.
- [ ] `EXPLAIN ANALYZE` on every slow query.
- [ ] Vacuum + analyze in post-hook (or scheduled).
- [ ] pgbouncer in front for many-threaded CI.
- [ ] Tuned autovacuum on hot tables.

## Checklist (Redshift)

- [ ] Right `dist` and `sort` chosen at table creation.
- [ ] Vacuum + analyze on a schedule.
- [ ] Concurrency Scaling enabled on the dbt queue.
- [ ] Encoding via `analyze compression` if you've left defaults.
- [ ] No catastrophic cross-node shuffles in query plans.
