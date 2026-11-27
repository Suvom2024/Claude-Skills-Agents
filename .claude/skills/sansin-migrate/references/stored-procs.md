# Migrating Stored Procedures to dbt

Stored procedures are the hardest legacy assets to migrate. They mix data transformation with control flow, parameters, and sometimes transactional logic. The good news: most of them can be expressed as set-based SQL — the procedural shell is almost always vestigial.

## Decision: translate, wrap, or keep

For each stored procedure, decide:

1. **Translate to dbt models** — the proc is doing data transformation that fits the dbt mental model. This is the right answer ~80% of the time.
2. **Wrap in a dbt run-operation** — the proc is doing one-off operational work (granting permissions, vacuuming, refreshing materialized views) that doesn't produce a table. Run it via `dbt run-operation`.
3. **Keep outside dbt entirely** — the proc requires multi-statement transactions, calls external services, or has procedural logic that genuinely doesn't translate. Keep it in the legacy system; treat its output as a source.

Most procs fall into category 1. Watch for the false signal that "this proc is procedural so it must be irreducibly procedural" — usually the loops can be eliminated.

## Translation patterns

### Single-step proc

The simplest case. The proc inserts/updates/replaces one table.

Legacy:

```sql
CREATE PROCEDURE sp_load_revenue AS
BEGIN
    TRUNCATE TABLE analytics.daily_revenue;
    INSERT INTO analytics.daily_revenue
    SELECT
        order_date,
        SUM(amount) AS revenue
    FROM analytics.fct_orders
    GROUP BY order_date;
END
```

dbt: one model.

```sql
-- models/marts/revenue/agg_revenue__daily.sql
{{ config(materialized='table') }}

select
    order_date,
    sum(amount_usd) as revenue_usd
from {{ ref('fct_orders') }}
group by 1
```

Done.

### Parameterized proc

Legacy:

```sql
CREATE PROCEDURE sp_load_revenue(@start_date DATE, @end_date DATE) AS
BEGIN
    DELETE FROM analytics.daily_revenue
    WHERE order_date BETWEEN @start_date AND @end_date;

    INSERT INTO analytics.daily_revenue
    SELECT order_date, SUM(amount)
    FROM analytics.fct_orders
    WHERE order_date BETWEEN @start_date AND @end_date
    GROUP BY order_date;
END
```

dbt: incremental model with vars.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='delete+insert',
    unique_key='order_date'
) }}

{% set start_date = var('start_date', '2020-01-01') %}
{% set end_date = var('end_date', current_date) %}

select
    order_date,
    sum(amount_usd) as revenue_usd
from {{ ref('fct_orders') }}
where order_date between '{{ start_date }}' and '{{ end_date }}'
group by 1
```

Run with `dbt run --select agg_revenue__daily --vars '{start_date: 2024-01-01, end_date: 2024-01-31}'`.

### Multi-step proc

Legacy proc that builds three tables in sequence.

```sql
CREATE PROCEDURE sp_build_customer_360 AS
BEGIN
    -- Step 1: clean orders
    TRUNCATE TABLE staging.orders_clean;
    INSERT INTO staging.orders_clean SELECT ...;

    -- Step 2: aggregate per customer
    TRUNCATE TABLE staging.customer_orders_agg;
    INSERT INTO staging.customer_orders_agg
    SELECT customer_id, SUM(amount), COUNT(*)
    FROM staging.orders_clean
    GROUP BY customer_id;

    -- Step 3: join with customer dim
    TRUNCATE TABLE marts.customer_360;
    INSERT INTO marts.customer_360
    SELECT c.*, o.* FROM dim_customer c LEFT JOIN staging.customer_orders_agg o ...;
END
```

dbt: chain of models with `ref()`s.

```
int_orders__cleaned.sql        (was step 1's output)
int_customer__orders_agg.sql   (was step 2's output)
customer_360.sql               (was step 3's output, now in marts)
```

Each model uses `ref()` to depend on the previous. `dbt build --select +customer_360` runs all three in order. The proc's sequencing is now expressed as a DAG, not as imperative steps.

### Cursor-based proc

Legacy:

```sql
CREATE PROCEDURE sp_score_customers AS
BEGIN
    DECLARE cur CURSOR FOR SELECT customer_id FROM dim_customers;
    OPEN cur;
    FETCH NEXT FROM cur INTO @customer_id;
    WHILE @@FETCH_STATUS = 0
    BEGIN
        DECLARE @score INT = 0;
        SELECT @score = COUNT(*) FROM fct_orders WHERE customer_id = @customer_id;
        UPDATE dim_customers SET score = @score WHERE customer_id = @customer_id;
        FETCH NEXT FROM cur INTO @customer_id;
    END;
END
```

This is set-based in disguise:

```sql
{{ config(materialized='table') }}

with order_counts as (
    select
        customer_id,
        count(*) as score
    from {{ ref('fct_orders') }}
    group by customer_id
)

select
    c.*,
    coalesce(oc.score, 0) as score
from {{ ref('dim_customers_base') }} c
left join order_counts oc on oc.customer_id = c.customer_id
```

The original ran in O(N) cursor iterations; the rewrite runs in one query. The cursor was the wrong tool.

### Conditional logic

Legacy:

```sql
CREATE PROCEDURE sp_load AS
BEGIN
    IF (SELECT COUNT(*) FROM staging.input_check) = 0
        THROW 50000, 'No input data', 1;

    INSERT INTO target SELECT ... FROM source;
END
```

dbt: split into a singular test (the input check) and a model (the load).

```sql
-- tests/assert_input_data_present.sql
select 1
where (select count(*) from {{ ref('stg_input_check') }}) = 0
```

```sql
-- models/marts/target.sql
{{ config(materialized='table') }}
select ... from {{ ref('stg_source') }}
```

`dbt build` runs the test before the model — if the test fails, the model is skipped.

### Dynamic SQL

Legacy:

```sql
CREATE PROCEDURE sp_pivot(@cols VARCHAR(MAX)) AS
BEGIN
    DECLARE @sql NVARCHAR(MAX) = 'SELECT customer_id, ' + @cols + ' FROM aggregated_table';
    EXEC sp_executesql @sql;
END
```

dbt: Jinja templating.

```sql
{% set cols = dbt_utils.get_column_values(table=ref('stg_orders'), column='product_category') %}

select
    customer_id,
    {% for col in cols -%}
        sum(case when product_category = '{{ col }}' then amount_usd end) as {{ col }}_revenue
        {%- if not loop.last %},{% endif %}
    {% endfor %}
from {{ ref('agg_orders__by_customer_category') }}
group by customer_id
```

Jinja gives compile-time dynamic SQL without the security and debugging concerns of runtime dynamic SQL.

## Wrapping in run-operation

For procs that don't produce a table — granting permissions, refreshing materialized views, archiving partitions — wrap in a macro called via `dbt run-operation`:

```sql
-- macros/grant_select_to_analyst.sql
{% macro grant_select_to_analyst() %}
    {% set sql -%}
        grant select on all tables in schema {{ target.schema }} to role analyst
    {%- endset %}
    {% do run_query(sql) %}
{% endmacro %}
```

```bash
dbt run-operation grant_select_to_analyst --target prod
```

## Things to fix during translation

Legacy procs accumulate cruft. Address as you migrate:

- **Dead code paths.** `IF 1=1 ... ELSE ...` branches.
- **Hardcoded environment-specific values.** Database names, schema names, file paths.
- **Outdated business logic.** `WHERE status != 'OLD_FLAG_FROM_2018'`.
- **No error handling.** Add tests in dbt that catch what the proc never validated.
- **Wrong joins.** Document and fix; coordinate with stakeholders if it changes outputs.
- **Missing documentation.** Add descriptions to the new dbt models.

## Equivalence validation

For every translated proc, validate output equivalence (see `equivalence-validation.md`):

1. Run the legacy proc against its inputs.
2. Run the dbt model against the same inputs.
3. Diff with `audit_helper.compare_relations`.
4. Investigate every difference.

Don't decommission the legacy proc until at least two production cycles have passed without divergence.

## When to keep the proc

A few legitimate cases:

1. **Multi-statement transactions with rollback.** dbt doesn't model transactions across models. If your business requires "all three tables update or none do," keep that orchestration in the proc and treat its output as a source for dbt.
2. **External service calls.** Procs that call REST APIs, file systems, or external commands. Keep them; let dbt read what they produce.
3. **Procedural complexity that's irreducibly procedural.** Genuine state machines, recursive algorithms with side effects, scheduled job orchestration. Rare but real.

In all these cases: the proc stays, but its output is a source in dbt. The benefit of dbt's lineage and testing still applies to everything downstream.
