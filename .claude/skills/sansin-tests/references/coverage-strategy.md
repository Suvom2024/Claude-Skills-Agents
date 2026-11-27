# Test Coverage Strategy

Coverage is not a percentage; it's a posture. The right amount of testing depends on what the model is for, who consumes it, and what the cost of a silent error would be. This rubric covers the high-leverage tests by model layer.

## The minimum viable suite

For every model, regardless of layer:

1. **`unique` on the primary key.**
2. **`not_null` on the primary key.**

If a model can't satisfy these, the model has a problem, not a testing gap. Either the grain is wrong (rows are duplicating in joins) or there is no primary key (which means downstream consumers can't reliably reference it).

## Staging-layer coverage

A staging model is a thin layer over a source. Test the things the source might break.

| Test | When to add |
|---|---|
| `unique` on the source's natural key | Always |
| `not_null` on the natural key | Always |
| `not_null` on every column you cast or transform | Always |
| `accepted_values` on enumerations | When the set of valid values is bounded |
| `relationships` to other staging models | If a foreign key exists in the source |
| `dbt_utils.expression_is_true` for invariants | When the source has an obvious invariant: `amount >= 0`, `created_at <= updated_at` |

Typical staging model: 4–8 tests.

## Intermediate-layer coverage

Intermediate models are not exposed to consumers, but they're load-bearing for marts. Test the assumptions you depend on.

| Test | When to add |
|---|---|
| `unique` + `not_null` on the intermediate's grain key | Always |
| `dbt_utils.equal_rowcount` against an upstream | When the intermediate should preserve row count (a pure rename, a 1:1 join) |
| Singular tests for invariants from joins | When the intermediate joins multiple tables — ensure no fan-out |

A common bug at this layer: a `left join` that fans out a row count. Always assert row count expectations.

Typical intermediate model: 3–6 tests.

## Mart-layer coverage

Marts are the contract. Test aggressively.

| Test | When to add |
|---|---|
| `unique` + `not_null` on the primary key | Always |
| `not_null` on every column that drives downstream logic | Always |
| `relationships` on every foreign key | Always (point at a `dim_` or upstream mart) |
| `accepted_values` on every enum column | When applicable |
| `dbt_expectations.expect_table_row_count_to_be_between` | Always — bound the expected size |
| `dbt_expectations.expect_row_values_to_have_recent_data` | Always for time-series marts — catches stale data |
| `dbt_expectations.expect_compound_columns_to_be_unique` | When uniqueness is multi-column |
| `dbt_expectations.expect_column_values_to_be_in_type_list` | When type drift is a real risk |
| Custom singular tests for business invariants | Always — at least one per mart capturing a domain-specific rule |

Typical mart model: 8–15 tests.

## Source-level coverage

Tests on sources catch problems at the boundary, before they cascade into the project.

```yaml
sources:
  - name: stripe
    tables:
      - name: charges
        loaded_at_field: _loaded_at
        freshness:
          warn_after: { count: 6, period: hour }
          error_after: { count: 24, period: hour }
        columns:
          - name: id
            tests:
              - unique
              - not_null
```

Always:

- `freshness` block on every source (warn + error).
- `unique` + `not_null` on the natural key of every source table.

Optional but valuable:

- `dbt_expectations.expect_table_row_count_to_be_between` on the source — catches loads that dropped data.
- `relationships` between sources where they exist.

## Snapshot coverage

```yaml
snapshots:
  - name: orders_snapshot
    columns:
      - name: dbt_scd_id
        tests: [unique, not_null]
      - name: order_id
        tests: [not_null]
```

Plus a singular test that confirms every key in the source has at least one snapshot row, and that no row has overlapping `dbt_valid_from` / `dbt_valid_to` periods.

## What not to test

Do not test:

- Every column on a wide staging model "for completeness". A `not_null` on a column that's nullable in the source is always going to fail; you'll silence it; now everyone ignores test failures.
- The identity transformation (`select * from upstream`). The upstream has its own tests.
- Distribution-level tests on tables under ~1000 rows. Sample size is too small for the test to be meaningful.
- Tests that block deployment for known-bad data you can't fix. Move them to `severity: warn` and put the data quality issue on the team's roadmap.

## Severity tuning

| Severity | When to use |
|---|---|
| `error` (default) | The test detects an issue that requires intervention before downstream consumption is safe. |
| `warn` | The test detects an issue that's worth knowing about but doesn't block. Track over time and act if the count grows. |

Use `warn` deliberately. Three tests demoted to warn quickly become a wall of yellow that nobody reads.

```yaml
- name: phone_number
  tests:
    - dbt_expectations.expect_column_values_to_match_regex:
        regex: '^\+?[0-9]{10,15}$'
        config:
          severity: warn
          warn_if: ">100"
          error_if: ">10000"
```

Thresholded warnings are powerful: silent under 100, yellow at 100–10000, red above 10000.

## Storing failures

For tests that fail occasionally, set `store_failures: true`:

```yaml
- name: order_id
  tests:
    - unique:
        config:
          store_failures: true
          schema: dbt_test_failures
```

The failing rows materialize to `dbt_test_failures.<test_name>`. Essential for debugging recurring data quality issues.

## Operational coverage

Tests that protect *production*, not just data correctness:

- **Source freshness** — `dbt source freshness` runs separately from `dbt test`. Wire it into a scheduled job.
- **Volume tests** — `expect_table_row_count_to_be_between` on every mart. Catches "the upstream silently halved" scenarios.
- **Recency tests** — `expect_row_values_to_have_recent_data` on every time-series mart. Catches "the load stalled but didn't fail" scenarios.

These three together cover ~80% of "bad data went to production" incidents.

## Enforcing the rubric

Use `dbt-project-evaluator` to fail CI when a model lacks the minimum coverage:

- Mart without `unique` + `not_null` on PK: error.
- Mart without `relationships` test on every FK: error.
- Source without freshness block: warning.

Don't make the rubric advisory. Without enforcement, coverage drifts down with every PR.

## Audit your coverage periodically

Once a quarter, review:

- Which tests fail most often? (`dbt_test_failures` schema or run logs.) Are they detecting real issues or just noise?
- Which models have no tests beyond the minimum? Add coverage where the consequence of failure is high.
- Which warnings have grown over time? Either fix the data or upgrade to error.

A test suite that's never reviewed is one that's silently rotting.
