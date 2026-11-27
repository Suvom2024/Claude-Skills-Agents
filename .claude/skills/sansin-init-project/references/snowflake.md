# Snowflake Profile and Project Setup

## Install the adapter

```bash
pip install dbt-snowflake
```

## profiles.yml template

Place in `~/.dbt/profiles.yml` for local dev. In CI, generate from environment variables.

```yaml
my_project:
  target: dev
  outputs:
    dev:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: "{{ env_var('SNOWFLAKE_USER') }}"
      password: "{{ env_var('SNOWFLAKE_PASSWORD') }}"
      role: "{{ env_var('SNOWFLAKE_ROLE', 'TRANSFORMER') }}"
      warehouse: "{{ env_var('SNOWFLAKE_WAREHOUSE', 'TRANSFORMING_XS') }}"
      database: "{{ env_var('SNOWFLAKE_DATABASE', 'ANALYTICS') }}"
      schema: "{{ env_var('SNOWFLAKE_SCHEMA', 'DBT_DEV') }}"
      threads: 8
      client_session_keep_alive: false
      query_tag: "dbt:{{ env_var('USER', 'unknown') }}"

    ci:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: "{{ env_var('SNOWFLAKE_CI_USER') }}"
      password: "{{ env_var('SNOWFLAKE_CI_PASSWORD') }}"
      role: TRANSFORMER_CI
      warehouse: TRANSFORMING_CI_XS
      database: ANALYTICS_CI
      schema: "{{ env_var('DBT_CI_SCHEMA') }}"
      threads: 16
      query_tag: "dbt:ci:{{ env_var('GITHUB_PR_NUMBER', 'unknown') }}"

    prod:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: "{{ env_var('SNOWFLAKE_PROD_USER') }}"
      password: "{{ env_var('SNOWFLAKE_PROD_PASSWORD') }}"
      role: TRANSFORMER_PROD
      warehouse: TRANSFORMING_PROD
      database: ANALYTICS
      schema: ANALYTICS
      threads: 16
      query_tag: "dbt:prod"
```

## Authentication options

Snowflake supports several auth methods. Pick based on the environment:

- **Password** — simple, works everywhere. Avoid in production for human users.
- **Key pair** (recommended for service accounts) — set `private_key_path` or `private_key`. Rotate annually.
- **OAuth** — for SSO-backed user auth.
- **SSO browser** — interactive, for local dev with strict identity providers.

Key-pair example:

```yaml
- type: snowflake
  account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
  user: "{{ env_var('SNOWFLAKE_USER') }}"
  private_key_path: "{{ env_var('SNOWFLAKE_PRIVATE_KEY_PATH') }}"
  private_key_passphrase: "{{ env_var('SNOWFLAKE_PRIVATE_KEY_PASSPHRASE') }}"
  ...
```

## Database, schema, and role design

Recommended layout:

| Environment | Database | Role | Warehouse | Notes |
|---|---|---|---|---|
| dev | `ANALYTICS_DEV` | `TRANSFORMER_DEV` | `TRANSFORMING_XS` | per-developer schema (`DBT_<USER>`) |
| ci | `ANALYTICS_CI` | `TRANSFORMER_CI` | `TRANSFORMING_CI_XS` | per-PR schema |
| prod | `ANALYTICS` | `TRANSFORMER_PROD` | `TRANSFORMING_PROD` | shared schemas |

Grants:

```sql
-- once at setup
grant usage on database raw to role transformer_dev;
grant usage on all schemas in database raw to role transformer_dev;
grant select on all tables in database raw to role transformer_dev;
grant select on all views in database raw to role transformer_dev;
grant select on future tables in database raw to role transformer_dev;
grant select on future views in database raw to role transformer_dev;

grant usage on warehouse transforming_xs to role transformer_dev;
grant ownership on database analytics_dev to role transformer_dev;
```

## Warehouse sizing for dev

For development, an `XSMALL` warehouse with auto-suspend at 60s is plenty. Move to `SMALL` only when iteration becomes painful. Resist the urge to size up — a faster warehouse hides slow queries.

## dbt_project.yml additions for Snowflake

```yaml
models:
  my_project:
    +snowflake_warehouse: "{{ env_var('DBT_SNOWFLAKE_WAREHOUSE', 'TRANSFORMING_XS') }}"
    marts:
      core:
        +cluster_by: ['order_date']      # apply where it pays off
```

## Common setup errors

- **`Failed to connect to DB: ... Account '<...>' does not exist`** — wrong account identifier. Use `<orgname>-<account>` (with the dash), not the legacy `<account>.<region>` format.
- **`Insufficient privileges to operate on database`** — role lacks `usage`. Run the grants above.
- **`Unable to find a profile for 'my_project'`** — `profile:` in `dbt_project.yml` doesn't match the top-level key in `profiles.yml`.
- **Slow queries on a "fast" warehouse** — auto-suspend kicked in between queries. Either bump the suspend timeout or accept the cold-start.
