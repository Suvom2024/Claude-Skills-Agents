---
name: author-model
description: >
  Write dbt models using staging / intermediate / marts conventions, with sources, seeds, and a portable style guide.
  Use when the user asks to "write a dbt model", "build a staging model", "create an intermediate model", "model this source",
  "add a fact or dim table", "define a source", "add a seed file", or wants help structuring a new piece of analytics SQL
  inside a dbt project.
metadata:
  version: "0.1.0"
---

# Author a dbt Model

Write models that fit the staging → intermediate → marts pattern, with consistent naming, clean SQL, and source declarations that make lineage explicit.

## Decide which layer the model belongs to

Before writing SQL, classify the model:

- **Staging (`stg_<source>__<entity>`)** — one model per source table. Renames columns, casts types, light cleaning. No joins. No business logic. The contract: "this is the cleaned-up version of the raw table."
- **Intermediate (`int_<entity>__<verb>`)** — purpose-built building blocks that reduce duplication across marts. Joins, pivots, unions, dedup logic. Not exposed to BI.
- **Marts (`fct_<entity>`, `dim_<entity>`)** — the consumer contract. Wide, well-named, well-documented. Powers dashboards, reverse-ETL, ML features.

If the question "is this for direct BI consumption?" is yes, it's a mart. If it's "I'll reuse this SQL in three other models," it's intermediate. If it's "this is what the source looks like, cleaned up," it's staging.

## Staging model template

```sql
{{ config(materialized='view') }}

with source as (
    select * from {{ source('stripe', 'charges') }}
),

renamed as (
    select
        id                          as charge_id,
        customer                    as customer_id,
        amount / 100.0              as amount_usd,        -- cents → dollars
        currency,
        status,
        captured                    as is_captured,
        cast(created as timestamp)  as created_at,
        cast(_loaded_at as timestamp) as ingested_at
    from source
)

select * from renamed
```

Rules for staging:

1. Pull from `{{ source(...) }}`, never from a hard-coded table name.
2. Rename to project conventions (`<entity>_id`, `..._at` for timestamps, `is_...` for booleans, `..._usd` for currency).
3. Cast types explicitly. Don't trust the source.
4. No joins, no aggregations, no window functions. If you need any of those, the model is intermediate or mart.
5. Always add `ingested_at` (or equivalent) so downstream models can reason about freshness.

## Intermediate model template

```sql
{{ config(materialized='ephemeral') }}

with orders as (
    select * from {{ ref('stg_shopify__orders') }}
),

order_items as (
    select * from {{ ref('stg_shopify__order_items') }}
),

aggregated as (
    select
        o.order_id,
        o.customer_id,
        o.created_at,
        sum(oi.quantity * oi.unit_price) as gross_revenue,
        count(oi.order_item_id)          as item_count
    from orders o
    left join order_items oi on oi.order_id = o.order_id
    group by 1, 2, 3
)

select * from aggregated
```

Rules for intermediate:

1. Always pull upstream models with `{{ ref(...) }}`. Never hardcode.
2. Name with a verb that describes what the model *does*: `int_orders__joined_with_items`, `int_users__deduplicated`.
3. Default to `ephemeral`. Switch to `view` for inspection or `table` if the model is reused widely and recompute is expensive.
4. Keep one CTE per logical step. Final `select` is plain `select * from <last_cte>`.

## Mart model template

```sql
{{ config(materialized='table') }}

with orders as (
    select * from {{ ref('int_orders__joined_with_items') }}
),

customers as (
    select * from {{ ref('stg_shopify__customers') }}
),

final as (
    select
        o.order_id,
        o.customer_id,
        c.email,
        c.country,
        o.gross_revenue,
        o.item_count,
        o.created_at,
        date_trunc('day', o.created_at) as order_date
    from orders o
    left join customers c on c.customer_id = o.customer_id
)

select * from final
```

Rules for marts:

1. Wide and friendly. BI users should not need to join.
2. Always include the natural key as the first column.
3. Date and timestamp columns: keep both the precise timestamp (`..._at`) and the truncated date (`..._date`) when useful.
4. Document every column in the corresponding `_<area>__models.yml`.

## Sources

Every staging model references a source. Sources live in `models/staging/<source>/_<source>__sources.yml`:

```yaml
version: 2

sources:
  - name: stripe
    description: "Stripe billing data, replicated nightly via Fivetran."
    database: raw
    schema: stripe
    loaded_at_field: _loaded_at
    freshness:
      warn_after: { count: 6, period: hour }
      error_after: { count: 24, period: hour }
    tables:
      - name: charges
        description: "Every Stripe charge, one row per attempt."
        columns:
          - name: id
            description: "Stripe charge ID."
            tests:
              - unique
              - not_null
```

A few non-obvious points:

- `loaded_at_field` + `freshness` powers `dbt source freshness`, which is essential for catching ingestion stalls.
- Source-level tests (`unique`, `not_null` on the primary key) catch problems at the boundary before they cascade.
- One YAML file per source system, not one giant file. Discoverability matters at scale.

## Seeds

Seeds are CSVs you commit to the repo, useful for small reference data: country lookups, plan-tier definitions, mapping tables. They live in `seeds/`. Define column types in `dbt_project.yml`:

```yaml
seeds:
  my_project:
    plan_tiers:
      +column_types:
        plan_id: integer
        plan_name: varchar(50)
        monthly_price_usd: numeric(10, 2)
```

Run with `dbt seed`. Seeds are not for big datasets — anything over ~1MB belongs in the warehouse, not git.

## Style guide essentials

- Lowercase keywords (`select`, not `SELECT`). Pick a side and stay consistent.
- Trailing commas at end of line, not leading.
- One column per line in `select` lists.
- Use CTEs liberally. Avoid subqueries in `from`.
- Final query is always `select * from <last_cte>` — easy to add a new step at the end.
- No `select *` except in CTEs that pull a full upstream model. In `final`, list every column.

The full style guide is in `references/style-guide.md`.

## Documentation contract

Every mart model gets a YAML entry:

```yaml
version: 2

models:
  - name: fct_orders
    description: "One row per completed order, with revenue and customer attributes."
    columns:
      - name: order_id
        description: "Surrogate primary key."
        tests:
          - unique
          - not_null
      - name: customer_id
        description: "Customer who placed the order."
        tests:
          - relationships:
              to: ref('dim_customers')
              field: customer_id
```

The `tests` block is non-negotiable for mart-level primary keys. See the `tests` skill for the full strategy.

## Additional resources

- `references/layered-architecture.md` — full explanation of the staging/intermediate/marts pattern, with edge cases and anti-patterns.
- `references/naming-conventions.md` — model, column, source, schema, exposure naming rules.
- `references/sources-and-seeds.md` — deep dive on source declarations, freshness, source tests, and seed patterns.
- `references/style-guide.md` — full SQL style guide.
- `examples/` — runnable staging, intermediate, and mart examples for a sample e-commerce dataset.
