---
name: macros
description: >
  Write reusable Jinja macros, use cross-adapter dispatch for dialect-specific SQL, and adopt the right packages
  (dbt-utils, codegen, dbt-expectations, dbt-project-evaluator). Use when the user asks to "write a macro", "use Jinja",
  "DRY up this SQL", "make this work on Snowflake and BigQuery", "use dispatch", "install a package", or "what macros
  should I have?"
metadata:
  version: "0.1.0"
---

# Macros and Jinja

Macros are reusable SQL fragments parameterized with Jinja. They are the answer to "I'm writing the same thing in five places". The discipline is to extract macros only after the third repetition — premature abstraction in dbt is as costly as in any codebase.

## When to write a macro

Write a macro when you have:

1. **A repeated SQL pattern** appearing in three or more models. Examples: a custom `last_n_days(n)` filter, a `clean_email(col)` function, a typed null handler.
2. **A test you've written twice** as a singular test. Promote to a generic test (see the `tests` skill).
3. **An adapter incompatibility** — same intent, different SQL on Snowflake vs BigQuery vs Databricks. Use dispatch (below).
4. **A pre-hook or post-hook step** that runs alongside model materialization — granting permissions, vacuuming, attaching tags.

Don't write a macro when:

- The pattern appears once. Inline SQL is more readable.
- The pattern is a join. Use a model.
- The macro takes more than four arguments. That's a sign it's doing too much.

## Macro basics

```sql
-- macros/clean_email.sql

{% macro clean_email(email_column) %}
    lower(trim({{ email_column }}))
{% endmacro %}
```

Used in a model:

```sql
select
    user_id,
    {{ clean_email('email') }} as email_clean
from {{ ref('stg_users') }}
```

Macros are textually expanded at compile time. The compiled SQL is what ships to the warehouse — there's no Jinja runtime in the warehouse.

## Dispatch — cross-adapter macros

The same logical operation often needs different SQL per adapter. dbt's `dispatch` mechanism resolves the right implementation at compile time:

```sql
-- macros/timestamp_diff_seconds.sql

{% macro timestamp_diff_seconds(later, earlier) %}
    {{ return(adapter.dispatch('timestamp_diff_seconds')(later, earlier)) }}
{% endmacro %}

{% macro default__timestamp_diff_seconds(later, earlier) %}
    extract(epoch from ({{ later }} - {{ earlier }}))
{% endmacro %}

{% macro snowflake__timestamp_diff_seconds(later, earlier) %}
    timestampdiff(second, {{ earlier }}, {{ later }})
{% endmacro %}

{% macro bigquery__timestamp_diff_seconds(later, earlier) %}
    timestamp_diff({{ later }}, {{ earlier }}, second)
{% endmacro %}
```

When the project runs against Snowflake, `snowflake__timestamp_diff_seconds` is invoked. Against BigQuery, the BigQuery version. The `default__` implementation is the fallback.

This is how `dbt_utils` and similar packages support every adapter from one interface. Use dispatch any time you write a macro that touches dialect-specific syntax.

## Jinja patterns you'll actually use

### Conditional logic

```sql
{% if target.name == 'prod' %}
  where event_at >= dateadd('day', -90, current_date)
{% else %}
  where event_at >= dateadd('day', -7, current_date)
{% endif %}
```

A common pattern: limit data volume in dev to keep iteration fast, full volume in prod.

### Looping over columns

```sql
{% set columns = ['email', 'phone', 'address_line_1'] %}

select
    user_id,
    {% for col in columns %}
        {{ col }} as {{ col }}_raw,
        case when {{ col }} is null then 1 else 0 end as {{ col }}_is_null{% if not loop.last %},{% endif %}
    {% endfor %}
from {{ ref('stg_users') }}
```

### Pulling column lists from the warehouse

```sql
{% set cols = adapter.get_columns_in_relation(ref('stg_users')) %}
```

Useful for generic patterns that need to know the schema (pivot helpers, audit macros). Costs a metadata round-trip at compile time, so use sparingly.

### Setting variables

```sql
{% set start_date = var('start_date', '2020-01-01') %}

select * from {{ ref('stg_orders') }}
where order_at >= '{{ start_date }}'
```

`var()` reads from `dbt_project.yml` or command-line `--vars`. Always provide a default.

## Recommended packages

Install via `packages.yml`. Pin major versions; don't pin patches.

### dbt-utils

The standard library every project should install. High-value macros:

- `dbt_utils.generate_surrogate_key(['col1', 'col2'])` — deterministic hash for composite keys.
- `dbt_utils.star(from=ref('upstream'), except=['col_to_drop'])` — `select *` minus specific columns.
- `dbt_utils.get_column_values(table=ref('upstream'), column='status')` — pivot helper.
- `dbt_utils.deduplicate(relation=ref('stg_users'), partition_by='user_id', order_by='updated_at desc')` — keep latest row per group.
- `dbt_utils.pivot(...)` and `dbt_utils.unpivot(...)` — wide-long transformations.

### codegen

Generates source YAML and base-model SQL from existing warehouse tables:

```bash
dbt run-operation generate_source --args '{schema_name: stripe, database_name: raw}'
dbt run-operation generate_base_model --args '{source_name: stripe, table_name: charges}'
```

Saves an hour of typing per source onboarding.

### dbt-expectations

Distribution-level tests covering ~50 patterns from Great Expectations. See the `tests` skill.

### dbt-project-evaluator

Linter for project structure and modeling conventions. Run periodically (CI or weekly) to catch:

- Models in the wrong layer (a `stg_` doing joins, an `int_` exposed to BI).
- Sources joined directly instead of through a staging model.
- Models with no tests.
- Missing primary key tests.

A great forcing function once the project has 50+ models.

### Specialized packages

- `dbt-codegen` for codegen extensions
- `dbt-meta-testing` for testing macros themselves
- `dbt_external_tables` if you read directly from cloud storage
- `dbt-profiler` for fast column profiling

Install only what's earning its keep. Each package adds version-management overhead.

## Hooks

Pre- and post-hooks are macros that run before or after a model:

```yaml
# dbt_project.yml
models:
  my_project:
    marts:
      core:
        +post-hook:
          - "grant select on {{ this }} to role analyst"
          - "alter table {{ this }} set tag (sensitivity = 'pii')"
```

Use hooks for:

- Permissions (grants).
- Tags / labels for cost attribution.
- Vacuum / analyze on Postgres/Redshift after big loads.
- Inserting into an audit log.

## Anti-patterns

1. **Macro that takes a relation and returns SQL strings concatenated with `+`.** Use Jinja, not string concat.
2. **A macro per model.** That's not abstraction — that's split-brain.
3. **Macros calling macros calling macros.** Three levels deep is the limit before debug becomes painful.
4. **Hardcoded adapter checks (`{% if target.type == 'snowflake' %}`) in models.** Use dispatch in a macro instead.
5. **`run_query()` in models.** It executes at compile time on the warehouse. Avoid unless you genuinely need metadata-driven SQL — and document the cost.

## Additional resources

- `references/jinja-patterns.md` — useful Jinja patterns: control flow, set operations, error handling.
- `references/dispatch-cross-adapter.md` — full dispatch reference, with templates for all four adapters.
- `references/packages.md` — recommended packages with selection criteria, pinning strategy, and security notes.
