# Layered Architecture: Staging, Intermediate, Marts

The three-layer pattern is the most widely adopted dbt convention. It works because each layer has a narrow responsibility, and the layer boundaries are obvious enough that newcomers can place a model correctly without asking.

## The layers

### Staging — the boundary

Staging models are 1:1 with source tables. There is exactly one staging model per source table. The staging layer is the only place that reads from `source()`.

Responsibilities:

- Rename columns to project conventions.
- Cast types explicitly.
- Light cleaning: trim whitespace, lowercase emails, parse JSON columns.
- Filter to logically valid rows (e.g., excluding test users if there's an obvious flag).

Non-responsibilities:

- No joins.
- No aggregations.
- No business logic.
- No window functions for transformation (one exception: deduplication).

The staging layer's job is to give the rest of the project a clean, consistent vocabulary. After staging, no model should ever care about a source's idiosyncratic naming.

### Intermediate — the building blocks

Intermediate models are reusable transformations that don't yet make sense to consumers. They exist because:

- The same join or aggregation is used by multiple marts.
- A mart would be too long without breaking it up.
- A complex transformation deserves its own testable surface.

Responsibilities:

- Joins.
- Pivots and unpivots.
- Window functions.
- Deduplication (when the source can have legitimate duplicates).
- Filtering for downstream contexts.
- Type-2 dimension construction.

Non-responsibilities:

- Not exposed to BI tools.
- Not exposed in dbt docs as "products".
- Not the contract surface — that's marts.

Default materialization: `ephemeral` for small, `view` for inspection-friendly, `table` for the heaviest reused intermediates.

### Marts — the contract

Marts are the consumer-facing layer. They power dashboards, ML pipelines, reverse-ETL, and APIs. Once a mart exists, *changing it is a breaking change* — treat it like a public API.

Responsibilities:

- Wide, well-named, well-documented tables.
- Consistent grain. One row per `<entity>` clearly stated in the description.
- Stable column names.
- Tests on every key column.
- Materialized as `table` (or `incremental` for high volume).

Non-responsibilities:

- Don't put intermediate logic here. If a mart is doing a complex transformation that's reused, hoist it into an `int_` model.
- Don't `ref()` a source from a mart. Always go through staging.

## Why this matters

The layering makes refactors local. If the source changes a column name, you fix one staging model. If business logic changes, you fix one intermediate. If a downstream consumer needs a new dimension, you add it to the mart.

The alternative — flat models that read sources directly and do everything — concentrates risk. Every change touches everything.

## Worked example

Source: a Stripe replication with `charges`, `customers`, `subscriptions`.

Goal: a `fct_revenue` mart powering an exec dashboard.

### Staging

```
models/staging/stripe/
├── _stripe__sources.yml
├── _stripe__models.yml
├── stg_stripe__charges.sql
├── stg_stripe__customers.sql
└── stg_stripe__subscriptions.sql
```

Each staging model is ~15 lines of `select with rename + cast`.

### Intermediate

```
models/intermediate/revenue/
├── _revenue__models.yml
├── int_charges__deduplicated.sql       # one row per charge_id, latest version
├── int_subscriptions__active_periods.sql # one row per subscription per active period
└── int_revenue__charge_attribution.sql # ties charges to subscriptions and customers
```

### Mart

```
models/marts/revenue/
├── _revenue__models.yml
├── _revenue__exposures.yml
└── fct_revenue.sql                     # one row per recognized revenue event
```

The mart pulls only from intermediates, applies final naming and projection, and is the consumer surface.

## Folder organization within layers

Within `staging/`, group by source system:

```
staging/
├── stripe/
├── shopify/
├── segment/
└── salesforce/
```

Within `intermediate/` and `marts/`, group by business area:

```
marts/
├── finance/
├── product/
├── marketing/
└── customer/
```

Avoid grouping marts by source system — once data is in the mart layer, it's been blended across sources, and "which source did this come from" is no longer the right organizing principle.

## Anti-patterns

### Skipping the staging layer

A mart that pulls from `source()` directly:

```sql
-- WRONG
select * from {{ source('stripe', 'charges') }}
```

Means every model that uses the source has to redo the renaming and casting. Multiply by 50 models and you have 50 places to update on the next source change.

### Marts that depend on each other

`fct_orders` reading from `fct_revenue`. This is a sign the layering is wrong. Either revenue should be intermediate, or the dependency should go through one.

A *dimension* used by a fact is fine: `fct_orders` reading `dim_customers`. But fact-on-fact suggests a missing intermediate.

### Intermediate models that are exposed to BI

If an `int_` model is what the dashboard reads, it's a mart. Rename it. (Don't compromise on the naming — the convention has value because it's enforced.)

### Unbounded intermediate sprawl

100 intermediate models, used by 5 marts. Most of those intermediates are used once. Inline them. The intermediate layer's value is *reuse*; without reuse, it's just file count.

## When to break the pattern

Pure pattern-purity has costs. Acceptable deviations:

- A `seed` referenced directly by a mart, with no staging step. (Seeds are tiny and don't change shape.)
- A trivial reference table that never moves and skips intermediate.
- One-off ad hoc analyses in `analyses/`. They don't follow staging/intermediate/marts at all.

Stick to the pattern for everything else. Consistency beats local optimization.
