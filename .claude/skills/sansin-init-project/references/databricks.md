# Databricks Profile and Project Setup

## Install the adapter

```bash
pip install dbt-databricks
```

Use `dbt-databricks`, not the older `dbt-spark` — `dbt-databricks` has Unity Catalog support, better performance, and is actively maintained.

## profiles.yml template

```yaml
my_project:
  target: dev
  outputs:
    dev:
      type: databricks
      catalog: "{{ env_var('DATABRICKS_CATALOG', 'main') }}"
      schema: "{{ env_var('DBT_SCHEMA', 'dbt_dev') }}"
      host: "{{ env_var('DATABRICKS_HOST') }}"
      http_path: "{{ env_var('DATABRICKS_HTTP_PATH') }}"
      token: "{{ env_var('DATABRICKS_TOKEN') }}"
      threads: 8

    ci:
      type: databricks
      catalog: ci
      schema: "{{ env_var('DBT_CI_SCHEMA') }}"
      host: "{{ env_var('DATABRICKS_HOST') }}"
      http_path: "{{ env_var('DATABRICKS_CI_HTTP_PATH') }}"
      token: "{{ env_var('DATABRICKS_CI_TOKEN') }}"
      threads: 16

    prod:
      type: databricks
      catalog: prod
      schema: marts
      host: "{{ env_var('DATABRICKS_HOST') }}"
      http_path: "{{ env_var('DATABRICKS_PROD_HTTP_PATH') }}"
      token: "{{ env_var('DATABRICKS_PROD_TOKEN') }}"
      threads: 16
```

## Authentication

- **Personal access token** (PAT) — works everywhere, simplest. Rotate at least every 90 days.
- **OAuth (M2M)** — service-principal auth via `client_id` / `client_secret`. Recommended for production.
- **Azure Active Directory** — for Azure Databricks workspaces with AAD-backed auth.

OAuth example:

```yaml
- type: databricks
  auth_type: oauth
  client_id: "{{ env_var('DATABRICKS_CLIENT_ID') }}"
  client_secret: "{{ env_var('DATABRICKS_CLIENT_SECRET') }}"
  ...
```

## Compute target: SQL warehouse vs cluster

`http_path` determines what dbt runs on:

- **Serverless SQL warehouse** (`http_path: /sql/1.0/warehouses/<id>`) — recommended. Fast warmup, auto-scaling, photon by default. The right choice for almost everyone.
- **Pro SQL warehouse** — non-serverless equivalent. Use if serverless isn't available in your region.
- **All-purpose cluster** (`http_path: /sql/protocolv1/o/<workspace>/<cluster>`) — slow startup, but useful if you have non-dbt workloads sharing the cluster.
- **Job cluster** — created on demand. Cheapest for batch but adds startup latency to every dbt run.

For dev: small serverless warehouse with auto-stop at 5 min. For prod: medium serverless, depending on volume.

## Catalog, schema, and IAM design

Unity Catalog (UC) is the modern model. Avoid the legacy hive_metastore unless you have a strong reason.

| Environment | Catalog | Schema | Notes |
|---|---|---|---|
| dev | `dev` | `dbt_<user>` | per-engineer schema |
| ci | `ci` | `dbt_pr_<number>` | per-PR |
| prod | `prod` | `staging`, `intermediate`, `marts` | shared |

Required UC permissions for the dbt principal:

```sql
grant use catalog on catalog dev to `dbt-dev`;
grant create schema on catalog dev to `dbt-dev`;
grant use schema on schema dev.dbt_jdoe to `dbt-dev`;
grant create table on schema dev.dbt_jdoe to `dbt-dev`;
grant select on schema raw.events to `dbt-dev`;
```

## dbt_project.yml additions for Databricks

```yaml
models:
  my_project:
    +file_format: delta
    +location_root: "{{ env_var('DBT_LOCATION_ROOT', 's3://my-bucket/dbt/') }}"
    marts:
      core:
        +liquid_clustered_by: ['order_date']
```

Almost everything should be `delta` format. Avoid `parquet` unless you have a specific reason — Delta gets you ACID, time travel, deletion vectors, and efficient merge.

## Liquid clustering vs Z-order vs partition

In modern Databricks (Runtime 13.3+):

- **Liquid clustering** (`liquid_clustered_by`) — recommended default for most tables. Adapts as data evolves; works with `merge`.
- **Z-order** — older, requires periodic `OPTIMIZE ... ZORDER BY ...`. Migrate to liquid where possible.
- **Partition by date** — use only for very large tables (> ~10TB) or where partition-pruning is essential. Liquid is usually a better default.

## Photon

Photon (the vectorized engine) is enabled by default on serverless and on most cluster types. Confirm: in the SQL warehouse settings, "Photon" should be on.

## Common setup errors

- **`PERMISSION_DENIED: User does not have USE CATALOG on Catalog 'main'`** — UC grants missing. Run the grants above.
- **`Cluster terminated. Reason: TIMEOUT`** — the cluster auto-stopped during a long compile. Use a serverless warehouse instead.
- **`Provided HTTP path is invalid`** — wrong format. Serverless warehouses use `/sql/1.0/warehouses/<id>`, all-purpose clusters use `/sql/protocolv1/o/<workspace>/<cluster>`.
- **Slow first query**, fast subsequent — cluster cold-start. Tune `auto_stop_mins` higher or use serverless.
