# dbt-expectations Reference

`dbt-expectations` (calogica/dbt_expectations) ports the most useful Great Expectations assertions to dbt. Install via `packages.yml`:

```yaml
packages:
  - package: calogica/dbt_expectations
    version: [">=0.10.0", "<0.11.0"]
```

This reference catalogs the high-value tests by category. Not exhaustive — see the package docs for the full list.

## Row count and volume

### `expect_table_row_count_to_be_between`

Bounds the expected row count.

```yaml
- name: fct_orders
  tests:
    - dbt_expectations.expect_table_row_count_to_be_between:
        min_value: 1000
        max_value: 100000000
```

Set on every mart. Catches "the upstream silently halved" or "we accidentally produced 10x rows" scenarios. The bounds should be wide enough to avoid false positives but narrow enough to catch order-of-magnitude regressions.

### `expect_table_row_count_to_equal`

For models where the count is exact and known.

### `expect_table_row_count_to_equal_other_table`

Cross-model row count check.

```yaml
- dbt_expectations.expect_table_row_count_to_equal_other_table:
    compare_model: ref('fct_orders_legacy')
```

Useful during migrations to confirm equivalence.

## Recency / freshness

### `expect_row_values_to_have_recent_data`

Asserts at least one row has a recent timestamp.

```yaml
- dbt_expectations.expect_row_values_to_have_recent_data:
    column_name: order_at
    datepart: day
    interval: 1
```

Set on every time-series mart. Catches stalled loads where the upstream stopped delivering but didn't fail.

## Column distribution

### `expect_column_values_to_be_between`

Bounds column values.

```yaml
- name: gross_revenue_usd
  tests:
    - dbt_expectations.expect_column_values_to_be_between:
        min_value: 0
        max_value: 1000000
        row_condition: "order_status != 'cancelled'"
```

Use `row_condition` to skip rows where the bound doesn't apply.

### `expect_column_quantile_values_to_be_between`

Bounds a specific quantile (e.g., the 99th percentile must be under N).

```yaml
- dbt_expectations.expect_column_quantile_values_to_be_between:
    quantile: 0.99
    min_value: 0
    max_value: 10000
```

Better than `expect_column_values_to_be_between` when outliers are legitimate but the bulk of the distribution should be bounded.

### `expect_column_mean_to_be_between`

```yaml
- dbt_expectations.expect_column_mean_to_be_between:
    min_value: 50
    max_value: 200
```

Catches drift in average values.

### `expect_column_stdev_to_be_between`

For variance monitoring.

## Format / regex

### `expect_column_values_to_match_regex`

```yaml
- name: customer_email
  tests:
    - dbt_expectations.expect_column_values_to_match_regex:
        regex: '^[^@]+@[^@]+\.[^@]+$'
        config:
          severity: warn
```

Validate format. Use `severity: warn` if some legitimately bad values exist in legacy data.

### `expect_column_values_to_not_match_regex`

The complement — fail if values match (e.g., catch placeholder strings).

## Type / nullability

### `expect_column_values_to_be_in_type_list`

Guards against type drift.

```yaml
- name: order_id
  tests:
    - dbt_expectations.expect_column_values_to_be_in_type_list:
        column_type_list: ['varchar', 'string', 'character varying']
```

### `expect_column_values_to_be_of_type`

Stricter — single allowed type.

## Multi-column constraints

### `expect_compound_columns_to_be_unique`

```yaml
- name: order_line_items
  tests:
    - dbt_expectations.expect_compound_columns_to_be_unique:
        column_list: ['order_id', 'line_item_id']
```

Better than building a surrogate key just for testing.

### `expect_column_pair_values_a_to_be_greater_than_b`

```yaml
- dbt_expectations.expect_column_pair_values_a_to_be_greater_than_b:
    column_A: updated_at
    column_B: created_at
    or_equal: True
```

## Aggregations

### `expect_column_sum_to_be_between`

```yaml
- name: gross_revenue_usd
  tests:
    - dbt_expectations.expect_column_sum_to_be_between:
        min_value: 100000
        max_value: 100000000
```

Bounds the total. Catches large under- or over-counting.

### `expect_column_distinct_count_to_be_between`

```yaml
- name: customer_id
  tests:
    - dbt_expectations.expect_column_distinct_count_to_be_between:
        min_value: 100
        max_value: 1000000
```

Cardinality monitoring.

## Comparison

### `expect_column_values_to_be_in_set`

Like `accepted_values` but with package conventions.

```yaml
- dbt_expectations.expect_column_values_to_be_in_set:
    value_set: ['pending', 'paid', 'shipped']
```

### `expect_column_values_to_be_increasing`

For event tables where a sequence column should be monotonic.

```yaml
- name: event_id
  tests:
    - dbt_expectations.expect_column_values_to_be_increasing:
        sort_column: event_at
```

## Composing tests

The full power emerges with multiple tests on a single column:

```yaml
- name: charge_amount_usd
  tests:
    - not_null
    - dbt_expectations.expect_column_values_to_be_between:
        min_value: 0
        max_value: 1000000
    - dbt_expectations.expect_column_quantile_values_to_be_between:
        quantile: 0.99
        max_value: 10000
        config:
          severity: warn
    - dbt_expectations.expect_column_sum_to_be_between:
        min_value: 100000
        max_value: 100000000
```

Together: the column is non-null, every value is between 0 and 1M, the 99th percentile is under 10K (warn), and the total is in expected range.

## Severity tuning

Most `dbt-expectations` tests are sensitive — distribution drift happens. Use thresholds:

```yaml
- dbt_expectations.expect_column_values_to_match_regex:
    regex: '^\+?[0-9]{10,15}$'
    config:
      severity: warn
      warn_if: ">10"
      error_if: ">1000"
```

Silent under 10 failures, warn at 10-1000, error above 1000.

## Performance

`dbt-expectations` tests vary widely in cost:

- Cheap: row count, simple column bounds, regex.
- Medium: distinct counts, sums.
- Expensive: quantiles, stdev (full table sort or aggregation).

For expensive tests, run on a subset:

```yaml
- dbt_expectations.expect_column_quantile_values_to_be_between:
    quantile: 0.99
    min_value: 0
    row_condition: "order_date >= current_date - interval '7 days'"
```
