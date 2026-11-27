# Postgres and Redshift Profile and Project Setup

These are different products with similar SQL surfaces. The dbt adapter is different (`dbt-postgres` vs `dbt-redshift`), and the tuning model is different. Don't conflate them.

## Postgres

### Install

```bash
pip install dbt-postgres
```

### profiles.yml template

```yaml
my_project:
  target: dev
  outputs:
    dev:
      type: postgres
      host: "{{ env_var('PG_HOST', 'localhost') }}"
      port: "{{ env_var('PG_PORT', 5432) | as_number }}"
      user: "{{ env_var('PG_USER') }}"
      password: "{{ env_var('PG_PASSWORD') }}"
      dbname: "{{ env_var('PG_DATABASE', 'analytics') }}"
      schema: "{{ env_var('DBT_SCHEMA', 'dbt_dev') }}"
      threads: 4
      sslmode: prefer
      keepalives_idle: 0
```

### Roles and grants

```sql
create role transformer with login password '<password>';
grant connect on database analytics to transformer;
grant usage on schema raw to transformer;
grant select on all tables in schema raw to transformer;
alter default privileges in schema raw grant select on tables to transformer;
grant create on database analytics to transformer;
```

### dbt_project.yml additions for Postgres

```yaml
models:
  my_project:
    +indexes:
      - columns: ['order_id']
        unique: true
      - columns: ['customer_id']
```

Indexes are essential. Postgres without an index on the filter column does sequential scans — fine on small tables, painful on large ones.

### Maintenance

- **Autovacuum** runs by default but tuning matters on write-heavy tables. Set `autovacuum_vacuum_scale_factor` lower for fact tables.
- **`ANALYZE`** updates statistics. Without recent stats, the query planner picks bad plans. Run after large loads.
- **`REINDEX`** if indexes bloat. Rare in modern Postgres but worth knowing.

### Postgres for dbt — when it's the right choice

- Small to medium projects (< ~1TB).
- Mixed-workload databases where the analytics layer is one consumer of an OLTP system.
- DuckDB-flavored local development setups.

For pure analytics at scale, the cloud warehouses are a better fit.

## Redshift

### Install

```bash
pip install dbt-redshift
```

### profiles.yml template

```yaml
my_project:
  target: dev
  outputs:
    dev:
      type: redshift
      host: "{{ env_var('REDSHIFT_HOST') }}"
      port: 5439
      user: "{{ env_var('REDSHIFT_USER') }}"
      password: "{{ env_var('REDSHIFT_PASSWORD') }}"
      dbname: "{{ env_var('REDSHIFT_DATABASE') }}"
      schema: "{{ env_var('DBT_SCHEMA', 'dbt_dev') }}"
      threads: 8
      keepalives_idle: 240
      sslmode: require
      ra3_node: true                    # set true for RA3 instances; affects table design
```

For Redshift Serverless: `host` is the workgroup endpoint, `port` 5439, otherwise identical.

For IAM-based auth:

```yaml
- type: redshift
  method: iam
  cluster_id: my-cluster
  iam_profile: my-profile
  ...
```

### dbt_project.yml additions for Redshift

```yaml
models:
  my_project:
    +sort: 'order_date'
    +dist: 'customer_id'
    +sortstyle: compound
```

`distkey` and `sortkey` are Redshift's equivalent of partition + cluster. Get them right at table creation; changing later requires a full reload.

Guidance:

- Pick `dist` to colocate joins. The most-joined column is usually the right choice.
- Pick `sort` for the column most often filtered. Compound sortkey for one-column filters; interleaved for multi-dimensional filters (rarely worth it).
- For RA3 nodes, distribution matters less than on legacy DC2 — the storage layer is decoupled.

### Maintenance

- **`VACUUM`** reclaims space and re-sorts. After large updates or deletes, vacuum the affected tables. Auto-vacuum runs but isn't aggressive.
- **`ANALYZE`** updates table statistics. Run after vacuum.
- **AQUA** (Advanced Query Accelerator) is automatic on supported instance types — nothing to configure.
- **Concurrency Scaling** spawns transient clusters on demand. Enable on the workload management queue dbt uses.

### Workload management

Redshift's workload management (WLM) routes queries to queues. Dedicate a queue for dbt with appropriate concurrency and memory. A common pattern:

- Queue 1: BI tools, short queries, high concurrency.
- Queue 2: dbt, long queries, modest concurrency.
- Queue 3: ad hoc users, burst capacity.

Without queue separation, a slow dbt run starves BI users.

## Adapter-specific notes

### Materializations

| Materialization | Postgres | Redshift |
|---|---|---|
| view | yes | yes |
| table | yes | yes |
| incremental | yes (`delete+insert` default) | yes (`append` and `delete+insert`) |
| materialized_view | yes (refreshable) | yes (auto refresh on RA3) |
| ephemeral | yes | yes |

### Incremental specifics

- **Postgres**: `delete+insert` is default. `merge` available in Postgres 15+ (use `incremental_strategy='merge'`).
- **Redshift**: `append` is fastest; use `delete+insert` if you need upserts. `merge` is supported but expensive on large tables.

## Common setup errors

- **`SSL connection has been closed unexpectedly`** — set `keepalives_idle` (Redshift especially). Long-running compiles drop otherwise-idle connections.
- **`permission denied for schema`** — grants. Re-run the grants block above.
- **Slow `delete+insert` on Redshift** — table needs vacuum + analyze, or the `unique_key` isn't covered by the sortkey, or the table has too many columns being touched.
- **`Transaction block already in progress`** on Postgres — usually means a prior dbt run crashed mid-transaction. Reconnect.
