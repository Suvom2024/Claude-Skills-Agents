---
name: semantic-layer
description: >
  Define metrics, dimensions, entities, and saved queries with MetricFlow — dbt's semantic layer. Use when the user
  asks to "define a metric", "set up the semantic layer", "use MetricFlow", "make a metric reusable across BI tools",
  "build a saved query", "what's the difference between a measure and a metric", or wants centralized metric
  definitions instead of duplicated SQL across dashboards.
metadata:
  version: "0.1.0"
---

# Define Metrics with MetricFlow

The semantic layer turns dbt models into a typed, queryable graph of metrics and dimensions. You define metrics once in YAML; downstream tools (BI dashboards, LLM analytics agents, ad hoc queries) consume them through `dbt sl query`. The payoff: no more "which dashboard is right?" — there's one definition.

## When to invest in the semantic layer

Adopt MetricFlow when **any** of these are true:

1. The same metric is computed differently in two or more places (Looker, Tableau, an ad hoc notebook).
2. New metrics take days because every team rederives the SQL.
3. You want to expose metrics to a programmatic consumer (Slack bots, AI agents, email digests) and don't want each consumer to re-implement the math.

If you have one BI tool, a small team, and metrics rarely change, the semantic layer can wait. Don't introduce it because it's trendy — it's real complexity.

## Core concepts

| Concept | What it is |
|---|---|
| **Semantic model** | A wrapper around a dbt model that declares its entities, measures, and dimensions. |
| **Entity** | A reference to a "thing" — `customer`, `order`, `product`. Comes in three types: primary, foreign, natural. |
| **Measure** | An aggregatable column with an aggregation function: `sum(revenue)`, `count_distinct(user_id)`. |
| **Dimension** | A column you slice and filter by: `customer_country`, `order_date`. Has a type (categorical or time). |
| **Metric** | A user-facing number derived from measures. Can be simple, ratio, derived, cumulative, or conversion. |
| **Saved query** | A pre-defined metric+dimension+filter combination you can re-run with one command. |

## A complete example

Start with a fact model — `fct_orders` — that has the right grain (one row per order).

```yaml
# models/marts/sales/_sales__semantic_models.yml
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
        description: "Total revenue, including tax and shipping."
        agg: sum
        expr: gross_revenue_usd
      - name: order_count
        description: "Number of orders."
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

Then define metrics on top:

```yaml
# models/marts/sales/_sales__metrics.yml
metrics:
  - name: gross_revenue
    description: "Gross revenue across all orders."
    type: simple
    label: "Gross Revenue"
    type_params:
      measure: gross_revenue

  - name: average_order_value
    description: "Mean revenue per order."
    type: ratio
    label: "AOV"
    type_params:
      numerator: gross_revenue
      denominator: order_count

  - name: weekly_active_customers
    description: "Distinct customers who placed an order in the trailing 7 days."
    type: cumulative
    type_params:
      measure: order_count
      window: 7 days
      grain_to_date: day
```

Query a metric:

```bash
dbt sl query --metrics gross_revenue --group-by metric_time__week,order_status --order metric_time__week
```

## The five metric types

### simple

Direct expression of a measure. Most metrics start here.

### ratio

Numerator over denominator. Common: AOV, conversion rate, % of total. Define each side as a measure first.

### derived

A formula combining other metrics: `gross_margin = revenue - cogs`. Useful when the components are themselves shared metrics.

### cumulative

Running totals over a window: WAU, 30-day rolling revenue, lifetime value-to-date. Set `window` and (optionally) `grain_to_date`.

### conversion

Percentage of one event followed by another within a window. Funnels and activation rates.

## Saved queries

A saved query bundles a metric + dimensions + filter:

```yaml
saved_queries:
  - name: weekly_revenue_by_country
    description: "Weekly revenue split by customer country, last 12 weeks."
    label: "Weekly Revenue by Country"
    query_params:
      metrics:
        - gross_revenue
      group_by:
        - metric_time__week
        - customer__country
      where:
        - "{{ Dimension('order__order_status') }} = 'completed'"
        - "{{ TimeDimension('metric_time') }} >= dateadd('week', -12, current_date)"
```

Run with `dbt sl query --saved-query weekly_revenue_by_country`.

Saved queries are how you ship reusable analyses to BI tools and agents without each consumer rebuilding the GROUP BY.

## Naming conventions

- **Entity names**: singular (`customer`, not `customers`).
- **Measure names**: snake_case, no metric prefix (`gross_revenue`, not `metric_gross_revenue`).
- **Metric names**: snake_case, business-readable. The `label` is the display name in BI.
- **Dimension names**: snake_case. Time dimensions end in `_date` or `_at`.

## How the semantic layer relates to models

The semantic layer sits **on top of** marts; it doesn't replace them. The mart defines the shape (one row per order, with revenue, dates, FKs). The semantic model declares which columns are measures, which are dimensions, and how to navigate to other entities.

The dependency direction is: source → staging → intermediate → mart → semantic model → metric → saved query.

## Common mistakes

1. **Defining metrics on a model with the wrong grain.** If `fct_orders` has one row per order line, `count(order_id)` double-counts. Re-aggregate to the right grain in a mart, then layer a semantic model on top.
2. **Skipping primary-entity declaration.** Without a primary entity, MetricFlow can't join. Every semantic model needs exactly one primary entity.
3. **Putting joins in the semantic model.** The semantic model declares relationships via entities — the joins happen at query time. Don't pre-join in the underlying SQL "for performance" without testing.
4. **Cumulative metrics without `agg_time_dimension`.** They'll fail with cryptic errors. Set `agg_time_dimension` in the semantic model's `defaults`.
5. **Hand-tuning SQL to match what MetricFlow generates.** MetricFlow chooses the SQL. If it's slow, fix the underlying mart or add appropriate clustering, not the semantic layer config.

## Operations

- `dbt parse` validates semantic config without compiling models. Run on every commit.
- `dbt sl validate` is the dedicated validator with friendlier errors.
- `dbt sl list metrics` enumerates everything defined.
- The dbt Cloud Semantic Layer API (a v0.2.0 plugin feature) exposes metrics to BI tools natively. With dbt Core, query via `dbt sl query` or use the open-source `mf` CLI.

## Additional resources

- `references/metricflow-basics.md` — entities, measures, dimensions explained with diagrams.
- `references/advanced-metrics.md` — cumulative, derived, conversion metrics with worked examples.
- `references/saved-queries.md` — saved-query patterns for executive dashboards, weekly reports, and AI agents.
