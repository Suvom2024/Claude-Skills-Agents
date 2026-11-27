---
name: debug
description: >
  Diagnose dbt failures — failed runs, Jinja errors, compile errors, test failures, source freshness errors,
  permission errors, and schema drift. Use when the user says "my dbt run failed", "explain this dbt error",
  "this Jinja is broken", "test is failing but data looks right", "compile error", "I get a permission denied",
  or pastes a dbt error message.
metadata:
  version: "0.1.0"
---

# Debug a dbt Failure

Most dbt errors fall into a small number of categories. This skill walks through the diagnosis path for each. Always reproduce the failure locally before changing anything — many "weird" errors disappear with `dbt clean && dbt deps`.

## Step 0: Reproduce locally

```bash
dbt clean              # remove target/ and dbt_packages/
dbt deps               # reinstall packages
dbt parse              # validates YAML + Jinja without running SQL
dbt compile --select <model_name>     # compiles without running
dbt run --select <model_name>         # runs the single failing model
```

If `dbt parse` fails, the issue is in YAML or Jinja, not SQL. If `dbt compile` succeeds but `dbt run` fails, the issue is in the warehouse-executed SQL (or permissions). Triage from there.

## Common error categories

### 1. Compilation errors — Jinja or YAML

Symptoms: error before any SQL is sent to the warehouse. Mentions `jinja2` or refers to a YAML file.

- **Undefined macro / variable** — a macro is referenced before being installed (`dbt deps`) or the name is misspelled. Run `dbt list-macros` and grep.
- **Templating delimiters** — `{{` and `}}` mismatched, or a stray `{%` without `%}`.
- **`source()` or `ref()` not found** — the named source/model isn't defined, or the YAML file isn't in a path dbt scans (`source-paths`, `model-paths`).
- **YAML structure** — wrong indentation, missing `version: 2`, `models:` block where `sources:` was expected.

Diagnose with `dbt parse` (faster than `dbt compile`, validates only the manifest).

### 2. Compile-time SQL errors

Symptoms: `dbt compile` fails with a SQL error.

- **Cyclic ref()** — model A refs model B refs model A. Run `dbt ls --select +<model>` to see the upstream chain.
- **Missing `is_incremental()` guard** — the model uses `{{ this }}` outside an `is_incremental()` block, which fails the first run.
- **Adapter-specific Jinja** — `{% if target.type == 'snowflake' %}` referenced but `target.type` is something else.

### 3. Runtime SQL errors (warehouse rejected the SQL)

Symptoms: `dbt run` fails partway. The error message comes from the warehouse.

- **`column does not exist`** — schema drift. The upstream changed; a downstream model still references the old column. Search for the column name; update or pin to a snapshot.
- **`type mismatch`** — staging didn't cast types (or cast differently across batches). Audit the staging model.
- **`division by zero`** — protect with `nullif`: `revenue / nullif(orders, 0)`.
- **`relation does not exist`** — the warehouse object isn't there. Either `dbt run` skipped a dependency (run with `--full-refresh` or fix the DAG), or the schema/database is wrong in the profile.
- **`out of memory` / `query exceeded resources`** — see the `performance-cost` skill.

### 4. Test failures

Symptoms: `dbt test` reports failed tests but `dbt run` succeeded.

- **`unique` test failing** — duplicate keys. Either the source has dupes (fix in staging with `dbt_utils.deduplicate` or `qualify row_number() over (...)`) or your join fans out (audit the `int_` model).
- **`not_null` failing** — null in a column you didn't expect. Investigate when nulls started appearing; often correlates with a recent source change.
- **`relationships` failing** — orphan FKs. Either the parent dimension is missing rows (incomplete load) or the child references a logically valid but unloaded ID. Decide whether to add `where parent_id is not null` or fix the source.
- **`accepted_values` failing** — new enum value in the source. Update the test (and the schema documentation) or push back to the source team if the value is invalid.
- **Distribution tests (`dbt-expectations`) failing** — usually correct; the data legitimately deviated. Investigate before silencing.

To inspect failures:

```bash
dbt test --select <model> --store-failures
```

Then query `dbt_test_failures.<test_name>` to see the offending rows.

### 5. Source freshness errors

```
Source freshness: error_after exceeded for source.my_project.stripe.charges
```

The `loaded_at_field` value is older than `error_after`. Causes:

- Ingestion is broken (most common). Page the data ingestion team or owner.
- The `loaded_at_field` column points at the wrong column.
- Time zone mismatch — the value is fresh in UTC but the warehouse compares in a local zone.

Check the actual `max(<loaded_at_field>)` against `current_timestamp` directly.

### 6. Permission errors

```
permission denied for schema analytics
```

- The dbt role lacks `usage` on the schema or `select` on the upstream tables.
- The role lacks `create` on the target schema.
- Cross-database refs require explicit grants on Snowflake (`grant usage on database raw to role transformer`).
- BigQuery: missing `roles/bigquery.dataViewer` on the source dataset, or missing `roles/bigquery.dataEditor` on the target.

Snowflake-specific: a recently created object may be invisible to the role until grants propagate. Try `dbt run --full-refresh`.

### 7. Profile / connection errors

- **`failed to connect`** — wrong host, wrong port, network policy. Test the credentials with the warehouse's CLI before debugging dbt.
- **`profiles.yml not found`** — env var `DBT_PROFILES_DIR` points at the wrong place, or the file is in `~/.dbt/` but the runner is in a container that doesn't mount it.
- **`target not found`** — the profile defines `dev` but you're invoking `--target prod`.

### 8. Slow runs

If a run isn't failing but is too slow:

- Run with `--threads <N>` to parallelize. Default is often 1 or 4; production projects on a big warehouse can comfortably use 8–16.
- Check `target/run_results.json` for the slowest models. The few longest models dominate runtime.
- See the `performance-cost` skill for query-level tuning.

## Diagnosing techniques

### Compile and inspect

```bash
dbt compile --select <model>
cat target/compiled/my_project/models/marts/sales/fct_orders.sql
```

This is the actual SQL hitting the warehouse. Almost every "weird Jinja behavior" reveals itself here.

### Run with `--debug`

```bash
dbt --debug run --select <model>
```

Verbose output including every SQL statement and timing. Useful for "what is dbt actually doing right now?"

### Use `target/run_results.json`

After any run, this file has:

- Status of every model and test.
- Timing.
- Warehouse query IDs (Snowflake) — paste these into the warehouse UI to see the query plan.

### Bisect on commits

When a model used to work and now doesn't:

```bash
git bisect start
git bisect bad
git bisect good <known_good_sha>
# at each step, run dbt build --select <model>
```

`git bisect` finds the offending commit in O(log n) steps. Underused.

## Anti-patterns when debugging

1. **Editing the compiled SQL in `target/`.** It's regenerated on every compile; you'll lose your changes. Edit the source.
2. **Using `dbt run --full-refresh` to fix every error.** Often masks the real issue (wrong unique key, broken incremental logic). Reproduce on incremental first.
3. **Adding `where 1=1` to silence a test.** That's not debugging; it's hiding.
4. **Not reading the actual error message.** dbt's errors are usually quite specific. Read the bottom of the trace.

## Additional resources

- `references/common-errors.md` — verbatim error messages with diagnoses.
- `references/jinja-debugging.md` — patterns for tracing Jinja: `log()`, `{{ debug() }}`, `dbt-jinja-explorer`.
- `references/performance-debug.md` — diagnostic recipes for slow runs and slow tests.
