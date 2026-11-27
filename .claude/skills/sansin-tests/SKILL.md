---
name: tests
description: >
  Add data tests to dbt models — generic tests, singular tests, custom generic tests, dbt-expectations patterns,
  severity tuning, and a coverage strategy that scales. Use when the user asks to "add tests", "test this model",
  "what tests should I write?", "set up data quality checks", "use dbt-expectations", "make this test a warning",
  or is reviewing test coverage.
metadata:
  version: "0.1.0"
---

# Add Tests to dbt Models

Tests are dbt's data-quality contract. A model without tests will eventually break silently. The goal is not 100% coverage — it's *the right* coverage, applied consistently.

## The minimum bar

Every model must have, at minimum:

1. A `unique` test on its primary key.
2. A `not_null` test on its primary key.

If a model can't satisfy these two, either it doesn't have a primary key (which is itself a problem) or the upstream data is broken (which is exactly what tests should catch).

For mart-layer models, also add:

3. `relationships` tests on every foreign key, pointing at the parent dimension.
4. `accepted_values` on any low-cardinality categorical column where the set of valid values is known.

## Generic tests (built-in)

dbt ships with four generic tests. Apply them in YAML:

```yaml
version: 2

models:
  - name: fct_orders
    columns:
      - name: order_id
        tests:
          - unique
          - not_null
      - name: customer_id
        tests:
          - not_null
          - relationships:
              to: ref('dim_customers')
              field: customer_id
      - name: status
        tests:
          - accepted_values:
              values: ['pending', 'shipped', 'delivered', 'returned', 'cancelled']
```

These four (`unique`, `not_null`, `relationships`, `accepted_values`) cover ~70% of real-world tests.

## Singular tests

A singular test is a `.sql` file in `tests/` that returns rows when the assertion fails. The test passes when the query returns zero rows.

```sql
-- tests/assert_orders_revenue_is_positive.sql

select order_id, gross_revenue
from {{ ref('fct_orders') }}
where gross_revenue < 0
```

Use singular tests for:

- One-off invariants specific to one model.
- Cross-model checks (sums match between two tables, joins don't lose rows).
- Anything you'd write as a SQL spot-check before shipping a PR.

## Custom generic tests

When you find yourself writing the same singular test on five different models, promote it to a generic. Generic tests are macros in `tests/generic/` that take `model` and `column_name`:

```sql
-- tests/generic/test_positive_value.sql

{% test positive_value(model, column_name) %}

select {{ column_name }}
from {{ model }}
where {{ column_name }} <= 0

{% endtest %}
```

Then use it like any built-in:

```yaml
- name: gross_revenue
  tests:
    - positive_value
```

## dbt-expectations

`dbt-expectations` extends generic tests with ~50 distribution-level assertions: "column values are in a quantile range", "row count is between X and Y", "column is monotonically increasing". Install via `packages.yml`.

High-value tests from `dbt-expectations` to consider:

- `expect_table_row_count_to_be_between` — alert on volume drops or surges.
- `expect_column_values_to_match_regex` — email format, ID format.
- `expect_column_values_to_be_in_type_list` — guard against schema drift.
- `expect_compound_columns_to_be_unique` — multi-column uniqueness without writing a singular test.
- `expect_row_values_to_have_recent_data` — freshness at the model level (complements source freshness).

```yaml
- name: fct_orders
  tests:
    - dbt_expectations.expect_table_row_count_to_be_between:
        min_value: 1000
        max_value: 1000000
    - dbt_expectations.expect_row_values_to_have_recent_data:
        column_name: order_at
        datepart: day
        interval: 1
```

## Severity: error vs warn

By default, a failing test errors and stops downstream models. Sometimes you want a softer signal:

```yaml
- name: customer_email
  tests:
    - dbt_expectations.expect_column_values_to_match_regex:
        regex: '^[^@]+@[^@]+\.[^@]+$'
        config:
          severity: warn
          warn_if: ">10"
```

Use `severity: warn` for:

- Tests where occasional failures are expected (data has a small known % of bad rows).
- Distribution tests where a single anomaly shouldn't block the pipeline.
- Tests you're rolling out and tuning.

Do **not** silence a failing test by demoting it to `warn` to keep the pipeline green. Either fix the data or fix the test.

## Test thresholds

```yaml
config:
  severity: error
  error_if: ">100"
  warn_if: ">10"
```

This says: 1–10 failures = silent, 11–100 = warning, 101+ = error. Useful when small failure counts are acceptable but you want a tripwire on degradation.

## Coverage strategy

Don't aim for "every column tested." Aim for:

- **Every primary key**: `unique` + `not_null`.
- **Every foreign key**: `relationships` + `not_null`.
- **Every column that drives logic**: status enums, type discriminators, currency codes — `accepted_values`.
- **Every revenue/quantity/count column in marts**: a `positive_value` or quantile test.
- **Every model**: a row-count sanity test at the model level (`expect_table_row_count_to_be_between`).
- **Every model with a date filter**: a `recent-data` test.

The result: a fact table typically has 8–15 tests. A staging model has 2–4. A pure mart with no derivation has 4–6.

## Where to declare tests

| Test scope | Location |
|---|---|
| Column-level generic tests | `_<area>__models.yml` next to the model |
| Model-level generic tests (row count, recency) | Same YAML, under the model entry, not a column |
| Source-level tests | `_<source>__sources.yml` |
| Singular tests | `tests/<descriptive_name>.sql` |
| Custom generic tests | `tests/generic/<test_name>.sql` |

## Running tests

```bash
dbt test                                  # run all tests
dbt test --select fct_orders              # tests on one model
dbt test --select source:stripe           # tests on one source
dbt test --select fct_orders+             # model and everything downstream
dbt test --select state:modified+         # only tests on changed models (slim CI)
dbt build --select fct_orders+            # rebuild and test in DAG order
```

## Storing test failures

Set `store_failures: true` to materialize failing rows for inspection:

```yaml
- name: order_id
  tests:
    - unique:
        config:
          store_failures: true
          schema: dbt_test_failures
```

This writes the failing rows to `dbt_test_failures.<test_name>`. Essential for debugging recurring failures.

## Common mistakes

1. **No tests on staging models.** Staging is the boundary; problems caught here don't cascade. At minimum: `unique` + `not_null` on the surrogate key, `not_null` on every column you cast.
2. **`relationships` test pointing at a model that's a view of the same upstream.** Self-referential and meaningless. Point at a real dimension table.
3. **Tests in singular form when generics exist.** If you wrote it twice, promote it.
4. **Ignoring warnings.** Warnings exist to be fixed, not displayed and forgotten. Set up a check that fails CI if warning count grows.
5. **Testing data inputs to the warehouse with dbt tests.** dbt tests run after data is loaded. For input validation, use a tool that runs *before* loading.

## Additional resources

- `references/generic-tests.md` — full reference of built-in generic tests with examples.
- `references/custom-tests.md` — patterns for writing custom generic tests, including parameterized tests.
- `references/dbt-expectations.md` — every dbt-expectations test categorized by use case.
- `references/coverage-strategy.md` — opinionated coverage rubric by model layer and table type.
