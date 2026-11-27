# Jinja Patterns for dbt

A working catalog of Jinja patterns useful in dbt projects. Most patterns appear once or twice across a project; recognize them when you see them and copy when needed.

## Variables and defaults

```sql
{% set start_date = var('start_date', '2020-01-01') %}
{% set max_lookback_days = var('max_lookback_days', 30) %}
```

Always provide defaults. `var('foo')` without a default raises a compile error if `foo` isn't set.

```sql
{% set environment = target.name %}                          -- 'dev', 'prod', etc.
{% set current_user = env_var('USER', 'unknown') %}          -- shell user
{% set git_sha = env_var('GIT_SHA', 'local') %}              -- CI commit
```

## Conditional logic by environment

```sql
{% if target.name == 'prod' %}
  where event_at >= dateadd('year', -3, current_date)
{% else %}
  where event_at >= dateadd('day', -7, current_date)
{% endif %}
```

Limit dev volume; expand in prod. Massive iteration speedup.

## Looping over column lists

```sql
{% set columns = ['email', 'phone', 'address_line_1'] %}

select
    user_id,
    {% for col in columns %}
        {{ col }} as {{ col }}_raw,
        case when {{ col }} is null then 1 else 0 end as {{ col }}_is_null
        {%- if not loop.last -%},{%- endif %}
    {% endfor %}
from {{ ref('stg_users') }}
```

`{%- ... -%}` (with hyphens) strips surrounding whitespace, keeping compiled SQL readable.

## Looping with index

```sql
{% for col in columns %}
    {{ col }} as col_{{ loop.index }}
{% endfor %}
```

`loop.index` (1-based), `loop.index0` (0-based), `loop.first`, `loop.last`, `loop.length`.

## Pulling column lists from the warehouse

```sql
{% set upstream_relation = ref('stg_users') %}
{% set columns = adapter.get_columns_in_relation(upstream_relation) %}

select
    {% for col in columns -%}
        {{ col.name }}{%- if not loop.last -%},{%- endif %}
    {% endfor %}
from {{ upstream_relation }}
```

Costs a metadata round-trip at compile time. Use only when SQL must be metadata-driven.

## Generating column aliases

```sql
{% macro safe_alias(col) -%}
    {%- if col in ['order', 'desc', 'select'] -%}
        "{{ col }}"
    {%- else -%}
        {{ col }}
    {%- endif -%}
{%- endmacro %}
```

Quote reserved words; leave others bare.

## Adapter-aware blocks

```sql
{% if target.type == 'snowflake' %}
  {{ dbt_utils.surrogate_key(['col1', 'col2']) }}
{% elif target.type == 'bigquery' %}
  generate_uuid()
{% endif %}
```

Use sparingly — prefer `adapter.dispatch` for anything reused. See `dispatch-cross-adapter.md`.

## Logging during compile

```sql
{% set my_value = 42 %}
{{ log("Computed value: " ~ my_value, info=True) }}
```

Visible in `dbt compile --debug` output. Use for tracing macro behavior.

## Raising compile errors

```sql
{% if not target.name in ['dev', 'ci', 'prod'] %}
    {{ exceptions.raise_compiler_error("Unknown target: " ~ target.name) }}
{% endif %}
```

Better than silent wrong behavior.

## The `is_incremental()` guard

```sql
select * from {{ ref('stg_events') }}

{% if is_incremental() %}
  where event_at > (select max(event_at) from {{ this }})
{% endif %}
```

`is_incremental()` returns true only when:

- The model is configured as `materialized='incremental'`.
- The target table already exists.
- `--full-refresh` was not specified.

`{{ this }}` is the model itself. Don't reference it outside an `is_incremental()` block — it doesn't exist on the first run.

## Setting variables from queries

```sql
{% set query %}
    select max(order_date) from {{ ref('fct_orders') }}
{% endset %}

{% set max_date_result = run_query(query) %}

{% if execute %}
    {% set max_date = max_date_result.columns[0].values()[0] %}
{% endif %}

select * from {{ ref('stg_orders') }}
where order_date > '{{ max_date }}'
```

`run_query` executes at compile time. The `{% if execute %}` guard is required because the query doesn't run during `dbt parse` (only `dbt compile` and `dbt run`).

Use sparingly — every `run_query` call costs a warehouse round-trip on every compile.

## Listing models / sources

```sql
{% set models = graph.nodes.values() | selectattr('resource_type', 'equalto', 'model') | list %}

{% for m in models %}
    {{ log(m.name, info=True) }}
{% endfor %}
```

The `graph` object exposes the project DAG. Useful for project-wide reports or audit macros.

## Conditional config

```sql
{{ config(
    materialized='incremental' if var('use_incremental', true) else 'table',
    unique_key='order_id'
) }}
```

Ternary in the config block. Useful for projects that toggle behavior via vars.

## Cleaning up multi-line strings

When generating long strings, Jinja whitespace can produce ugly compiled SQL. Patterns:

- `{%- ... %}` strips left whitespace.
- `{% ... -%}` strips right whitespace.
- `{%- ... -%}` strips both.

```sql
select
{%- for col in columns %}
    {{ col }}{%- if not loop.last %},{% endif %}
{%- endfor %}
from {{ ref('stg_table') }}
```

Compiles cleanly without trailing whitespace or extra newlines.

## Dispatching to adapter implementations

See `dispatch-cross-adapter.md` for the full pattern. The summary:

```sql
{% macro my_macro(arg) %}
    {{ return(adapter.dispatch('my_macro')(arg)) }}
{% endmacro %}

{% macro default__my_macro(arg) %}...{% endmacro %}
{% macro snowflake__my_macro(arg) %}...{% endmacro %}
```

## Things that don't work

- **Jinja in column comments inside CSV seeds.** Seeds aren't templated.
- **Jinja in a `where` clause processed by the warehouse.** Jinja runs at compile time; the warehouse never sees it.
- **`run_query` during parse.** The execute guard exists because of this.
- **`adapter.get_columns_in_relation` on a model that doesn't yet exist.** First-run failures. Wrap in an `is_incremental()` or existence check.
