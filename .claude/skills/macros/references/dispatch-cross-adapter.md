# Cross-Adapter Macros with Dispatch

dbt's `dispatch()` mechanism is how the same macro can compile to different SQL on different adapters. It's the foundation of `dbt_utils` and any portable dbt project that targets multiple warehouses.

## How dispatch works

A macro that uses dispatch has two parts:

1. The **interface macro** — what callers use. It contains a single `return(adapter.dispatch(...)())`.
2. One or more **implementation macros** — `<adapter>__<name>` for each warehouse, plus `default__<name>` as the fallback.

When the project compiles, dbt picks the implementation that matches the active adapter. If no exact match exists, it falls back to `default__`. Compilation fails if neither is found.

## A complete example

A macro that returns the SQL for "the timestamp N intervals ago":

```sql
-- macros/n_intervals_ago.sql

{% macro n_intervals_ago(n, interval='day') %}
    {{ return(adapter.dispatch('n_intervals_ago')(n, interval)) }}
{% endmacro %}

{% macro default__n_intervals_ago(n, interval) %}
    current_timestamp - interval '{{ n }} {{ interval }}'
{% endmacro %}

{% macro snowflake__n_intervals_ago(n, interval) %}
    dateadd({{ interval }}, -{{ n }}, current_timestamp())
{% endmacro %}

{% macro bigquery__n_intervals_ago(n, interval) %}
    timestamp_sub(current_timestamp(), interval {{ n }} {{ interval }})
{% endmacro %}

{% macro databricks__n_intervals_ago(n, interval) %}
    current_timestamp() - interval {{ n }} {{ interval }}
{% endmacro %}

{% macro postgres__n_intervals_ago(n, interval) %}
    current_timestamp - interval '{{ n }} {{ interval }}'
{% endmacro %}

{% macro redshift__n_intervals_ago(n, interval) %}
    dateadd({{ interval }}, -{{ n }}, current_timestamp)
{% endmacro %}
```

Use it like any macro:

```sql
select * from {{ ref('stg_events') }}
where event_at >= {{ n_intervals_ago(7, 'day') }}
```

## When to dispatch

Dispatch any macro that:

- Calls a function with adapter-specific syntax: `dateadd`, `date_trunc`, `string_agg` vs `listagg`.
- Generates DDL: schemas, types, comments, grants.
- Uses adapter-specific Jinja behavior: `adapter.get_relation`, `adapter.get_columns_in_relation` (these vary by adapter).
- Materializes data: full custom materializations.

Don't dispatch:

- Pure Jinja logic that doesn't emit SQL.
- Macros that emit dialect-neutral SQL (`select`, basic `case`, simple arithmetic).

## The `default__` implementation

Every dispatched macro must have a `default__` implementation. It's the fallback when an unsupported adapter is in use. Two strategies:

- **The "most common" SQL** — what works on the majority of adapters. Other adapters override.
- **An error message** — `{{ exceptions.raise_compiler_error("This macro is not supported on " ~ target.type) }}`. Use when the macro genuinely doesn't have a portable form.

The choice is between failing fast (raise error) and trying to work everywhere (most common SQL). Pick based on whether silent wrong behavior is worse than failing.

## Dispatch with packages

The 4-argument form of `adapter.dispatch` lets you control package precedence:

```sql
{% macro my_macro(arg) %}
    {{ return(adapter.dispatch('my_macro', macro_namespace='my_project')(arg)) }}
{% endmacro %}
```

When two packages define `snowflake__my_macro`, this resolves to the one in `my_project`. Combine with `dispatch:` in `dbt_project.yml` to override package macros project-wide:

```yaml
dispatch:
  - macro_namespace: dbt_utils
    search_order: ['my_project', 'dbt_utils']
```

Now any `dbt_utils.my_macro` call checks `my_project` first. Useful when you need a tweaked version of a `dbt_utils` macro without forking the package.

## Adapter list

The most common adapter values for `<adapter>__<name>`:

| Adapter | dispatch prefix |
|---|---|
| Snowflake | `snowflake__` |
| BigQuery | `bigquery__` |
| Databricks | `databricks__` |
| Postgres | `postgres__` |
| Redshift | `redshift__` |
| DuckDB | `duckdb__` |
| Spark (legacy) | `spark__` |
| Trino | `trino__` |

Match the value of `target.type`. When in doubt: `dbt run-operation log_target_type` with a small `print(target.type)` macro to confirm.

## Common dispatch patterns

### Adapter-aware string aggregation

```sql
{% macro string_agg_distinct(column, delimiter=', ') %}
    {{ return(adapter.dispatch('string_agg_distinct')(column, delimiter)) }}
{% endmacro %}

{% macro snowflake__string_agg_distinct(column, delimiter) %}
    listagg(distinct {{ column }}, '{{ delimiter }}')
{% endmacro %}

{% macro bigquery__string_agg_distinct(column, delimiter) %}
    string_agg(distinct cast({{ column }} as string), '{{ delimiter }}')
{% endmacro %}

{% macro postgres__string_agg_distinct(column, delimiter) %}
    string_agg(distinct cast({{ column }} as text), '{{ delimiter }}')
{% endmacro %}

{% macro databricks__string_agg_distinct(column, delimiter) %}
    array_join(collect_set({{ column }}), '{{ delimiter }}')
{% endmacro %}

{% macro redshift__string_agg_distinct(column, delimiter) %}
    listagg(distinct {{ column }}, '{{ delimiter }}')
{% endmacro %}
```

### Adapter-aware date truncation

```sql
{% macro date_trunc_to_period(period, column) %}
    {{ return(adapter.dispatch('date_trunc_to_period')(period, column)) }}
{% endmacro %}

{% macro default__date_trunc_to_period(period, column) %}
    date_trunc('{{ period }}', {{ column }})
{% endmacro %}

{% macro bigquery__date_trunc_to_period(period, column) %}
    date_trunc({{ column }}, {{ period }})
{% endmacro %}
```

(BigQuery's `date_trunc` argument order is reversed.)

### Adapter-aware median

```sql
{% macro median(column) %}
    {{ return(adapter.dispatch('median')(column)) }}
{% endmacro %}

{% macro default__median(column) %}
    percentile_cont(0.5) within group (order by {{ column }})
{% endmacro %}

{% macro bigquery__median(column) %}
    approx_quantiles({{ column }}, 100)[offset(50)]
{% endmacro %}
```

## Testing dispatched macros

The standard pattern is to write a `tests/generic/` test that exercises the macro on the active adapter:

```sql
-- tests/generic/test_n_intervals_ago_returns_past.sql
{% test n_intervals_ago_returns_past() %}
select 1
where {{ n_intervals_ago(1, 'day') }} >= current_timestamp
{% endtest %}
```

If the macro is broken, the test fails on whichever adapter you run.

For comprehensive coverage, run the test suite on every supported adapter in CI. Most projects can't justify the infrastructure for that, so they test on the primary adapter and rely on `dbt_utils`-style hand-validation for others.

## Anti-patterns

1. **No `default__` implementation.** The macro fails on any adapter you didn't anticipate. Always provide a default, even if it raises a friendly error.
2. **Dispatch where it's not needed.** A macro with one implementation doesn't need dispatch. Use dispatch when you actually have multiple implementations or are setting up for them.
3. **Adapter-specific Jinja inside non-dispatched macros.** `{% if target.type == 'snowflake' %}` inside a regular macro is the dispatch you should have written.
4. **Relying on the order of `default__` evaluation.** dbt picks `<adapter>__` first, then `default__`. Don't depend on more nuanced precedence.
