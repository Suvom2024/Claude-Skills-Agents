# dbt Packages

dbt's package ecosystem ships pre-built macros, tests, and models. Install via `packages.yml`, run `dbt deps`. This reference recommends what to install when, and how to evaluate new packages.

## Recommended core set

Install in every project:

```yaml
packages:
  - package: dbt-labs/dbt_utils
    version: [">=1.1.0", "<2.0.0"]
  - package: calogica/dbt_expectations
    version: [">=0.10.0", "<0.11.0"]
  - package: dbt-labs/codegen
    version: [">=0.12.0", "<0.13.0"]
```

### dbt_utils — the standard library

Cross-database SQL helpers. Most-used:

| Macro | What it does |
|---|---|
| `dbt_utils.generate_surrogate_key(['c1', 'c2'])` | Hash of the listed columns. Deterministic. |
| `dbt_utils.star(from=ref('upstream'), except=['col'])` | `select *` minus listed columns. |
| `dbt_utils.deduplicate(relation, partition_by, order_by)` | Keep latest row per group. |
| `dbt_utils.get_column_values(table, column)` | Returns distinct values — for pivots. |
| `dbt_utils.pivot(...)` / `dbt_utils.unpivot(...)` | Wide-long transforms. |
| `dbt_utils.union_relations(relations)` | Union with column matching. |
| `dbt_utils.equal_rowcount` (test) | Verify row-count parity between two relations. |
| `dbt_utils.expression_is_true` (test) | Generic test on any boolean expression. |
| `dbt_utils.unique_combination_of_columns` (test) | Multi-column uniqueness. |

Don't reinvent these.

### dbt_expectations — distribution tests

See `tests/references/dbt-expectations.md` for full coverage.

### codegen — boilerplate generation

```bash
dbt run-operation generate_source --args '{schema_name: stripe, database_name: raw}'
dbt run-operation generate_base_model --args '{source_name: stripe, table_name: charges}'
```

Saves typing on source onboarding. Run once per source, not per model.

## Specialized packages

Install when the use case applies.

### dbt-project-evaluator (dbt-labs)

Linter for project structure and modeling conventions. Catches:

- Models in the wrong layer.
- Missing tests.
- Direct source `ref()`s.
- Models without descriptions.
- Hardcoded references.

```yaml
- package: dbt-labs/dbt_project_evaluator
  version: [">=0.13.0", "<0.14.0"]
```

Run periodically (CI weekly) to catch drift. Treat the report as maintenance debt.

### dbt-meta-testing (tnightengale)

Tests your tests. Asserts every model has at least N tests, every model has a description, etc.

```yaml
- package: tnightengale/dbt_meta_testing
  version: [">=0.3.7", "<0.4.0"]
```

Worthwhile once you have a meta-coverage discipline.

### dbt-profiler (data-mie)

Generates a profile report for a model: row count, null rates, distinct counts, min/max per column. One-time analysis.

```yaml
- package: data-mie/dbt_profiler
  version: [">=0.8.0", "<0.9.0"]
```

```bash
dbt run-operation print_profile --args '{relation_name: fct_orders}'
```

Useful when adopting a new source — gives a concrete picture before building.

### dbt-external-tables (dbt-labs)

For projects that read directly from cloud storage (S3, GCS, Azure Blob) via external tables.

```yaml
- package: dbt-labs/dbt_external_tables
  version: [">=0.10.0", "<0.11.0"]
```

### audit_helper (dbt-labs)

Comparison utilities for migrations and refactors. Headlines:

- `audit_helper.compare_relations` — row-by-row diff of two relations.
- `audit_helper.compare_queries` — diff of two queries.
- `audit_helper.compare_column_values` — column-level diff.

```yaml
- package: dbt-labs/audit_helper
  version: [">=0.12.0", "<0.13.0"]
```

Essential for any non-trivial refactor or legacy migration.

### dbt-date / dbt-fiscal (calogica)

Date scaffolding and fiscal calendar utilities. Useful for finance-heavy projects.

```yaml
- package: calogica/dbt_date
  version: [">=0.10.0", "<0.11.0"]
```

### dbt-snow-utils, dbt-bigquery-utils, dbt-databricks-helpers

Adapter-specific extensions. Install if you find yourself writing adapter-specific Jinja repeatedly.

## Evaluating new packages

Before installing a package:

1. **Maintainer activity** — last commit, open issue count, response time.
2. **dbt version compatibility** — does it support your dbt version?
3. **Adapter coverage** — does it work with all your adapters?
4. **Dependency footprint** — does it pull in many other packages?
5. **License** — most packages are MIT or Apache; verify.
6. **Use case alignment** — does it solve a real recurring problem, or is it interesting but unused?

A package that adds 5 macros you'll never call is a liability — version-pinning overhead, dependency tree bloat, security review surface.

## Version pinning

Pin major and minor versions; allow patches:

```yaml
- package: dbt-labs/dbt_utils
  version: [">=1.1.0", "<2.0.0"]
```

This allows automatic patch updates (1.1.0 → 1.1.1) but blocks breaking changes (2.0.0).

When upgrading a major version:

1. Read the package CHANGELOG.
2. Update the version constraint in `packages.yml`.
3. Run `dbt deps`.
4. Run `dbt build` and watch for breakage.
5. Commit only after green.

## Dispatch and package precedence

When a package and your project both define the same macro, use `dispatch:` in `dbt_project.yml`:

```yaml
dispatch:
  - macro_namespace: dbt_utils
    search_order: ['my_project', 'dbt_utils']
```

Now `dbt_utils.<macro>` resolves to `my_project.<macro>` first. Useful for tweaking package behavior without forking.

## What not to install

- **Packages that haven't been updated in 12+ months.** Probably unmaintained.
- **Packages that solve problems you don't have.** Resist "looks useful".
- **Multiple packages with overlapping functionality.** Choose one, document why.
- **Internal company forks of public packages without strong justification.** Maintenance burden.

## Updating packages

Quarterly cadence is reasonable for most projects. For each package:

1. Check the current version.
2. Check the latest version.
3. Read the CHANGELOG between them.
4. Update one package at a time.
5. Run full `dbt build` after each.

Don't bulk-update. One change per PR — easier to bisect when something breaks.
