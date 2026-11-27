# Common dbt Errors — Verbatim Reference

Verbatim error messages, what they mean, and how to fix them. Search by the actual error text the user is seeing.

## Compilation / parse errors

### `Compilation Error: 'X' is undefined`

```
Compilation Error in model fct_orders (models/marts/fct_orders.sql)
  'my_macro' is undefined.
```

A macro or variable name doesn't exist.

- Misspelled — check the name.
- The macro lives in a package not yet installed — run `dbt deps`.
- The macro lives in a package whose namespace you forgot — `dbt_utils.my_macro` not `my_macro`.

### `Compilation Error: Could not find a source named 'X'.'Y'`

```
Compilation Error
  Could not find source 'shopify.orders'
```

- The source isn't declared in any `_<source>__sources.yml`.
- The source declaration is in a path dbt doesn't scan (check `source-paths` in `dbt_project.yml`).
- Typo in `source('...')`.

### `Compilation Error: Reference to model 'X' depends on a model that does not exist`

A `ref('X')` points to a model that has been deleted or renamed.

- Search for `ref('X')` and update.
- Run `dbt ls --resource-type model` to see what dbt actually sees.

### `Compilation Error: Encountered an error: 'tojson' is not callable`

Jinja syntax error. Common causes:

- Missing `{%- endif -%}` or `{%- endfor -%}`.
- Mismatched `{{` / `}}`.
- Used a Jinja filter that doesn't exist.

Run `dbt parse` to localize. The line number in the error is usually accurate.

### `Compilation Error: Found a cycle: A → B → A`

Two models reference each other directly or transitively. Run `dbt ls --select +<model>` to see the chain. One model needs to break the cycle — usually by extracting common logic to a third model.

## Database / runtime errors

### `Database Error: column "X" does not exist` (Postgres/Redshift)

### `Database Error in model fct_orders: Invalid column name 'X'` (Snowflake)

### `Database Error: Name X not found` (BigQuery)

The column referenced doesn't exist in the source.

- Schema drift — the source removed/renamed the column. Update the staging model.
- Typo in the SQL.
- The model is incremental and the column was added recently — `--full-refresh` once to apply schema changes, or set `on_schema_change='append_new_columns'`.

### `Database Error: relation "X" does not exist`

The warehouse object doesn't exist.

- The model wasn't built — check the DAG, run upstream first.
- Wrong schema/database — check the profile.
- The role lacks permission to see it — try with elevated permissions to confirm.

### `Database Error: division by zero`

Self-explanatory. Wrap with `nullif`:

```sql
revenue / nullif(orders, 0) as average_order_value
```

### `Database Error: type mismatch` / `cannot cast type X to Y`

A column has different types in different rows or batches.

- Cast explicitly in staging.
- For unions, ensure both sides have the same type per column.

### `Database Error: out of memory` / `out of resources`

Query is too big for the warehouse size.

- Add filters to reduce volume.
- Pre-aggregate before joining.
- Scale up the warehouse for the run.
- See the `performance-cost` skill.

## Test failures

### `Failure in test unique_X (models/.../X.yml)`

`unique` test failing.

```sql
-- Find the duplicates:
select <unique_key>, count(*) from <model> group by 1 having count(*) > 1
```

Causes:

- Source has duplicates — fix in staging with `dbt_utils.deduplicate`.
- Join fans out — audit the intermediate model.
- Incremental model produced duplicates — check `unique_key` and incremental strategy.

### `Failure in test not_null_X`

A NULL appeared in a column that shouldn't be nullable.

- Source change introduced NULLs.
- New rows from a different source have NULL.
- A `LEFT JOIN` is creating NULLs (consider `INNER JOIN` if those rows shouldn't exist).

### `Failure in test relationships_X`

Foreign key has values that don't exist in the parent dimension.

- The parent dim is incomplete.
- The child references logically valid but unloaded IDs.
- `--full-refresh` the parent dim to confirm.

### `Failure in test accepted_values_X`

A new value appeared.

- New value in the source — update the test to include it (and document).
- Bug in the source — push back to the source team.

## Source freshness errors

### `Source freshness error_after exceeded`

```
Source freshness check on stripe.charges
  loaded_at: 2024-01-15 02:00:00
  current: 2024-01-15 18:00:00
  threshold: 4 hours
  ERROR
```

- Ingestion is broken (page the upstream team).
- `loaded_at_field` points at the wrong column — check the source declaration.
- Time zone mismatch — verify with `select max(<loaded_at_field>) from <source>` directly.

## Permission errors

### `Database Error: permission denied for schema X` (Postgres/Redshift)

```sql
grant usage on schema X to role <dbt_role>;
grant select on all tables in schema X to role <dbt_role>;
alter default privileges in schema X grant select on tables to <dbt_role>;
```

The last line is critical — without it, future tables created in the schema won't be visible.

### `Database Error: SQL access control error: Insufficient privileges` (Snowflake)

```sql
grant usage on database X to role <dbt_role>;
grant usage on all schemas in database X to role <dbt_role>;
grant select on all tables in database X to role <dbt_role>;
grant select on future tables in database X to role <dbt_role>;
```

`future tables` is the Snowflake equivalent of `default privileges`.

### `Database Error: Access Denied: ... Permission bigquery.jobs.create denied` (BigQuery)

The service account lacks `roles/bigquery.jobUser` on the project.

```bash
gcloud projects add-iam-policy-binding <project> \
  --member='serviceAccount:dbt@<project>.iam.gserviceaccount.com' \
  --role='roles/bigquery.jobUser'
```

## Profile / connection errors

### `Could not find profile named 'X'`

The `profile:` value in `dbt_project.yml` doesn't match any top-level key in `~/.dbt/profiles.yml`.

```yaml
# dbt_project.yml
profile: 'my_project'

# ~/.dbt/profiles.yml
my_project:        # ← must match
  target: dev
  outputs: ...
```

### `Failed to connect: ... no such host`

- Wrong host in the profile.
- DNS issue.
- Network policy blocking the connection.
- Test directly: `psql -h <host>` for Postgres, or the equivalent CLI for the warehouse.

### `Profile target not found: 'prod'`

`--target prod` was used, but the profile only defines `dev` and `ci`. Add the missing target to `profiles.yml`.

## Incremental-specific errors

### `Database Error: Number of columns does not match` (after schema drift)

The upstream gained or lost a column. Set `on_schema_change`:

```sql
{{ config(
    materialized='incremental',
    on_schema_change='append_new_columns'
) }}
```

Then `--full-refresh` once, or wait for the next run.

### `merge: more than one source row matched the target` (Snowflake/BigQuery)

The `unique_key` isn't actually unique. Add a `unique` test on the `unique_key`. Investigate the source.

## Slow-run "errors"

These aren't errors but are common painpoints:

### `dbt run` taking 10x longer than usual

- Check `target/run_results.json` — find the slow models.
- Check warehouse query history for the slow queries.
- Recent change to a model materialization or upstream data?
- Recent warehouse autosuspend that left it cold-starting?

### Query times out

- Increase the warehouse timeout in the profile (`timeout_seconds` for some adapters).
- Or scale up the warehouse.
- Or rewrite the query — a timeout is usually a sign the SQL is wrong, not just slow.

### Long compile times

- Project has thousands of models. Use slim CI (`state:modified+`) to avoid recompiling everything.
- `dbt_packages/` is being reinstalled every run. Cache it in CI.
- A macro is calling `run_query` at compile time — costly per-compile.

## When the error message isn't enough

Run with verbose logging:

```bash
dbt --debug --log-level debug run --select <model>
```

Read `logs/dbt.log` for the full trace.

For warehouse-side issues, capture the query ID from `target/run_results.json` and inspect the query in the warehouse UI directly. Almost every "weird" error has a clearer explanation when you read the actual SQL the warehouse received.
