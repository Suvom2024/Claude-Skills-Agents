# MetricFlow Basics

MetricFlow is dbt's semantic layer. It turns dbt models into a graph of entities, measures, and dimensions, then compiles user requests like "weekly revenue by country" into the right SQL.

## Three-layer mental model

```
┌──────────────┐
│   Metrics    │   "Revenue, AOV, conversion rate" — what users ask for
├──────────────┤
│  Semantic    │   Entities, measures, dimensions — the typed graph
│   Models     │
├──────────────┤
│ dbt Models   │   The marts that hold the data — the physical layer
│ (Marts)      │
└──────────────┘
```

A metric reads from a measure; a measure aggregates a column; a column lives in a mart. Metrics and dimensions are the user-facing surface. Everything else is plumbing.

## Entities — how things connect

An entity represents a "thing" the data is about: customer, order, product. Entities have one of three types:

| Type | Meaning |
|---|---|
| `primary` | The thing this semantic model is about. Exactly one per semantic model. |
| `foreign` | A reference to another semantic model's primary entity. |
| `natural` | A weak reference — for entities that exist in multiple semantic models with the same identifier. Rare. |

Example: `orders` semantic model with `order` as primary, `customer` as foreign.

```yaml
entities:
  - name: order
    type: primary
    expr: order_id
  - name: customer
    type: foreign
    expr: customer_id
```

The `expr` is the column expression. Use just the column name in most cases. For composite keys, use a SQL expression: `expr: "concat(order_id, '-', line_id)"`.

## Measures — what you aggregate

A measure is an aggregatable column with an aggregation function.

```yaml
measures:
  - name: gross_revenue
    description: "Total revenue including tax."
    agg: sum
    expr: gross_revenue_usd

  - name: order_count
    agg: count
    expr: order_id

  - name: distinct_customers
    agg: count_distinct
    expr: customer_id
```

Supported aggregations: `sum`, `count`, `count_distinct`, `average` (alias `avg`), `min`, `max`, `median`, `percentile`, `sum_boolean`.

Measures are not user-facing. They're inputs to metrics.

## Dimensions — what you slice by

Dimensions have two types:

```yaml
dimensions:
  - name: order_date
    type: time
    type_params:
      time_granularity: day
    expr: order_at

  - name: order_status
    type: categorical
```

Time dimensions are first-class. MetricFlow handles time grain conversion (week → month → quarter → year).

Categorical dimensions are everything else: status, country, plan tier.

## Semantic model — putting it together

```yaml
semantic_models:
  - name: orders
    description: "One row per completed order."
    model: ref('fct_orders')

    defaults:
      agg_time_dimension: order_date

    entities:
      - name: order
        type: primary
        expr: order_id
      - name: customer
        type: foreign
        expr: customer_id

    measures:
      - name: gross_revenue
        agg: sum
        expr: gross_revenue_usd
      - name: order_count
        agg: count
        expr: order_id

    dimensions:
      - name: order_date
        type: time
        type_params:
          time_granularity: day
        expr: order_at
      - name: order_status
        type: categorical
```

Key fields:

- `model`: the dbt model this is based on. Must be a mart (or any model with the right grain).
- `defaults.agg_time_dimension`: the default time dimension for cumulative metrics.

## Metric types

### Simple

Direct expression of a measure.

```yaml
- name: gross_revenue
  type: simple
  type_params:
    measure: gross_revenue
```

### Ratio

Numerator over denominator. Both must be measures.

```yaml
- name: average_order_value
  type: ratio
  type_params:
    numerator: gross_revenue
    denominator: order_count
```

### Derived

A formula combining metrics.

```yaml
- name: gross_margin
  type: derived
  type_params:
    expr: revenue - cogs
    metrics:
      - name: revenue
      - name: cogs
```

### Cumulative

Rolling totals over a window.

```yaml
- name: weekly_active_customers
  type: cumulative
  type_params:
    measure: distinct_customers
    window: 7 days
    grain_to_date: day
```

### Conversion

Percentage of one event followed by another within a window.

```yaml
- name: signup_to_purchase_conversion
  type: conversion
  type_params:
    base_measure: signup_count
    conversion_measure: purchase_count
    entity: user
    window: 30 days
```

## Querying

```bash
# Simple metric
dbt sl query --metrics gross_revenue

# With grouping and filtering
dbt sl query --metrics gross_revenue --group-by metric_time__week,customer__country

# With time dimension
dbt sl query --metrics gross_revenue --group-by metric_time__week --order metric_time__week

# Multiple metrics
dbt sl query --metrics gross_revenue,order_count,average_order_value --group-by metric_time__day

# Filter
dbt sl query --metrics gross_revenue --where "{{ Dimension('order__order_status') }} = 'completed'"
```

Time dimensions are accessed as `metric_time__<grain>`: `metric_time__day`, `metric_time__week`, `metric_time__month`, `metric_time__quarter`, `metric_time__year`.

## Joins via entities

When a metric is requested with a dimension from a different semantic model, MetricFlow joins them via shared entities.

Example: `gross_revenue` is on `orders` semantic model; `customer__country` is on `customers` semantic model. Both have `customer` entity. MetricFlow generates the join automatically.

You don't write the join. You declare the entities once, and every metric-dimension combination "just works" if the graph is connected.

## Naming discipline

Naming matters more in the semantic layer than anywhere else, because consumers see these names directly.

- Metric names: `snake_case`, business-readable (`gross_revenue`, `weekly_active_customers`).
- Metric `label`: title-case display name (`"Gross Revenue"`, `"Weekly Active Customers"`).
- Measure names: `snake_case`, no `metric_` prefix.
- Entity names: singular (`customer`, not `customers`).
- Dimension names: `snake_case`. Time dimensions end in `_date` or `_at`.

## Where it goes wrong

1. **Wrong grain** — defining metrics on a model with multiple rows per business event. `count(order_id)` on a model that has one row per line item doesn't return order count.
2. **Missing primary entity** — joins fail without it.
3. **Pre-joined model + semantic model defining the same join** — double-join, wrong rows.
4. **Cumulative metrics without `agg_time_dimension`** — cryptic errors.
5. **Renaming a measure or metric without updating consumers** — breaks every dashboard that pulls from the semantic layer.

## Validation

```bash
dbt parse           # validates manifest including semantic config
dbt sl validate     # dedicated semantic-layer validator with friendlier errors
```

Run `dbt sl validate` on every commit that touches semantic config.
