# Translating Legacy SQL to dbt

Most legacy SQL translates well to dbt. The translation is mostly mechanical; the hard part is fixing the bugs and dead branches you discover along the way. This reference catalogs the common patterns.

## INSERT INTO target SELECT ... → table or incremental

Legacy:

```sql
INSERT INTO analytics.fct_orders
SELECT
    o.order_id, o.customer_id, o.amount
FROM raw.orders o
WHERE o.created_at >= '2024-01-01';
```

dbt equivalent (full refresh):

```sql
{{ config(materialized='table') }}

select
    o.order_id, o.customer_id, o.amount_usd
from {{ ref('stg_raw__orders') }} o
where o.created_at >= '2024-01-01'
```

If the legacy job runs incrementally (only inserts new rows since last run), translate to incremental:

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge'
) }}

select * from {{ ref('stg_raw__orders') }}
{% if is_incremental() %}
where created_at > (select max(created_at) from {{ this }})
{% endif %}
```

Add a lookback window if late-arriving data is possible.

## TRUNCATE + INSERT → table

Legacy:

```sql
TRUNCATE TABLE analytics.fct_orders;
INSERT INTO analytics.fct_orders SELECT ...;
```

dbt:

```sql
{{ config(materialized='table') }}
select ...
```

Trivial. dbt handles the truncate-and-replace pattern via `materialized='table'`.

## CREATE OR REPLACE TABLE → table

Same as truncate+insert. dbt's `table` materialization compiles to `CREATE OR REPLACE TABLE ... AS`.

## MERGE statements → incremental with merge strategy

Legacy:

```sql
MERGE INTO analytics.fct_orders t
USING staging.orders_new s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET
    t.amount = s.amount,
    t.status = s.status,
    t.updated_at = s.updated_at
WHEN NOT MATCHED THEN INSERT (order_id, customer_id, amount, status, updated_at)
    VALUES (s.order_id, s.customer_id, s.amount, s.status, s.updated_at);
```

dbt:

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge',
    merge_update_columns=['amount_usd', 'order_status', 'updated_at']
) }}

select * from {{ ref('stg_raw__orders') }}
{% if is_incremental() %}
where updated_at > (select max(updated_at) from {{ this }})
{% endif %}
```

dbt generates the equivalent `MERGE` automatically.

## CREATE TABLE AS SELECT (CTAS) → table

Legacy:

```sql
CREATE TABLE analytics.fct_orders AS
SELECT ... FROM raw.orders;
```

dbt:

```sql
{{ config(materialized='table') }}
select ... from {{ ref('stg_raw__orders') }}
```

## CREATE VIEW → view

Legacy:

```sql
CREATE OR REPLACE VIEW analytics.v_orders AS
SELECT ... FROM raw.orders WHERE status = 'active';
```

dbt:

```sql
{{ config(materialized='view') }}
select ... from {{ ref('stg_raw__orders') }} where status = 'active'
```

## UPDATE statements → incremental with merge

Legacy:

```sql
UPDATE analytics.fct_orders
SET status = 'cancelled'
WHERE order_id IN (
    SELECT order_id FROM cancellation_events WHERE event_at > sysdate - 1
);
```

This is harder. The dbt model rebuilds the truth from scratch every run rather than mutating in place:

```sql
{{ config(materialized='incremental', unique_key='order_id') }}

with orders as (
    select * from {{ ref('stg_raw__orders') }}
),
cancellations as (
    select distinct order_id from {{ ref('stg_raw__cancellation_events') }}
)

select
    o.order_id,
    o.customer_id,
    o.amount_usd,
    case when c.order_id is not null then 'cancelled' else o.status end as order_status,
    o.created_at,
    o.updated_at
from orders o
left join cancellations c on c.order_id = o.order_id

{% if is_incremental() %}
where o.updated_at > (select max(updated_at) from {{ this }})
   or c.order_id is not null
{% endif %}
```

The shift in mindset: dbt rebuilds derived state, doesn't mutate. The legacy `UPDATE` becomes a `JOIN` + `CASE` in the rebuild logic.

## DELETE statements → exclude in WHERE

Legacy:

```sql
DELETE FROM analytics.fct_orders WHERE created_at < sysdate - 730;
```

dbt:

```sql
{{ config(materialized='incremental') }}

select * from {{ ref('stg_raw__orders') }}
where created_at >= dateadd('day', -730, current_date)
```

The model now only includes the rolling window. Old data simply isn't materialized.

For incremental models, this requires a rebuild strategy (full refresh weekly, for example) since the incremental logic only adds new rows.

## Multi-step ETL → chain of models

Legacy: 5 sequential SQL tasks producing a final mart.

```
Task 1: truncate staging.orders_clean; insert staging.orders_clean from raw.orders;
Task 2: truncate staging.orders_with_items; insert staging.orders_with_items from staging.orders_clean joined with raw.items;
Task 3: ...
```

dbt: 5 models, dependencies via `ref()`.

```
stg_raw__orders.sql           ← reads from source
int_orders__cleaned.sql        ← reads stg_raw__orders
int_orders__with_items.sql     ← reads int_orders__cleaned + stg_raw__items
fct_orders.sql                 ← reads int_orders__with_items
```

Run with `dbt build --select +fct_orders`. dbt runs them in dependency order.

## Stored proc parameters → vars

Legacy:

```sql
CREATE PROCEDURE p_load_orders(@start_date DATE)
AS BEGIN
    INSERT INTO orders SELECT ... WHERE created_at >= @start_date
END
```

dbt:

```sql
{{ config(materialized='incremental') }}

{% set start_date = var('start_date', '2020-01-01') %}

select * from {{ ref('stg_raw__orders') }}
where created_at >= '{{ start_date }}'

{% if is_incremental() %}
  and created_at > (select max(created_at) from {{ this }})
{% endif %}
```

Pass at runtime: `dbt run --vars '{start_date: 2024-01-01}'`.

## Temp tables → CTEs or intermediate models

Legacy:

```sql
CREATE TEMP TABLE #orders_temp AS SELECT ... FROM raw.orders WHERE ...;
CREATE TEMP TABLE #items_temp AS SELECT ... FROM raw.items WHERE ...;
INSERT INTO target SELECT ... FROM #orders_temp JOIN #items_temp ON ...;
```

dbt: turn each temp table into a CTE within a single model:

```sql
{{ config(materialized='table') }}

with orders_temp as (
    select ... from {{ ref('stg_raw__orders') }} where ...
),
items_temp as (
    select ... from {{ ref('stg_raw__items') }} where ...
),
final as (
    select ... from orders_temp join items_temp on ...
)

select * from final
```

If a temp table is reused across multiple legacy procs, promote it to an intermediate model.

## Cursor-based loops → set-based SQL

Legacy:

```sql
DECLARE cur CURSOR FOR SELECT order_id FROM orders;
OPEN cur;
FETCH NEXT FROM cur INTO @order_id;
WHILE @@FETCH_STATUS = 0
BEGIN
    UPDATE order_summary SET ... WHERE order_id = @order_id;
    FETCH NEXT FROM cur INTO @order_id;
END
```

Almost always rewriteable as a single set-based query:

```sql
{{ config(materialized='table') }}

select
    o.order_id,
    /* the per-row computation, expressed as columns/CASE/aggregations */
    ...
from {{ ref('stg_raw__orders') }} o
```

If the loop genuinely needs procedural logic (multi-step transactions with rollback), the right answer may be to keep that step outside dbt and snapshot its output as a source.

## Dynamic SQL → Jinja

Legacy:

```sql
DECLARE @sql VARCHAR(MAX) = 'SELECT ' + @cols + ' FROM ' + @table;
EXEC(@sql);
```

dbt:

```sql
{% set cols = var('cols', ['col1', 'col2']) %}
{% set tbl = var('tbl', 'fct_orders') %}

select
    {% for col in cols %}{{ col }}{% if not loop.last %}, {% endif %}{% endfor %}
from {{ ref(tbl) }}
```

Jinja gives you compile-time templating without the security concerns of runtime dynamic SQL.

## Conditional joins → CASE WHEN or unioned models

Legacy:

```sql
IF @source = 'A'
    INSERT INTO target SELECT ... FROM source_a;
ELSE
    INSERT INTO target SELECT ... FROM source_b;
```

dbt typically wants both branches always materialized:

```sql
{{ config(materialized='table') }}

with source_a_records as (
    select 'A' as source, * from {{ ref('stg_source_a') }}
),
source_b_records as (
    select 'B' as source, * from {{ ref('stg_source_b') }}
)

select * from source_a_records
union all
select * from source_b_records
```

Now downstream consumers can filter by `source` at query time.

## Translation quality checks

For every translated model:

1. **Row count** matches legacy output (within tolerance for late-arriving data).
2. **Sum of key metrics** matches.
3. **Sample of 100 rows** has identical column values when compared by primary key.
4. **Edge cases** (NULLs, empty strings, very old/new dates, currency conversions) verified.

Use `audit_helper.compare_relations` for the diff.

## Common surprises during migration

1. **Dead code in the legacy job.** Always present. Remove during translation, document in PR.
2. **Wrong joins that nobody noticed.** A `LEFT JOIN` that should have been `INNER` — the legacy output had a few extra null rows everyone ignored. Fix.
3. **Implicit type casts.** Legacy SQL platforms sometimes coerce silently; dbt + cloud warehouse may not. Cast explicitly.
4. **Time zone handling.** Legacy often uses local TZ; UTC is the modern default. Normalize at the staging layer.
5. **`SELECT *` from changing sources.** Brittle. Replace with explicit column lists during migration.
