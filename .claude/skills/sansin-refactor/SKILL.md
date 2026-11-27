---
name: refactor
description: >
  Refactor bloated dbt models — break them into intermediates, modularize repeated logic, fix layer violations,
  and improve readability without changing semantics. Use when the user asks to "refactor this model", "this is too
  long", "break this up", "extract a CTE into an intermediate", "decompose this model", or wants to clean up
  technical debt in dbt SQL.
metadata:
  version: "0.1.0"
---

# Refactor a dbt Model

Refactoring is risky in dbt because the warehouse output must be identical before and after. Any drift in row count, column values, or sort order is a regression — even if the new code is "objectively cleaner". Always verify equivalence before merging.

## When to refactor

Refactor when **at least two** of these are true:

1. The model is over ~150 lines or has more than ~10 CTEs.
2. The same join or transformation appears in another model.
3. A junior teammate cannot describe what each CTE does in one sentence.
4. Compilation is slow or unreadable.
5. The model is doing the work of two layers (e.g., a `stg_` is doing a multi-table join).

Do not refactor:

- During a critical incident.
- Right before a release freeze.
- Without a way to verify equivalence (see "Equivalence checks" below).

## The refactoring patterns that pay off

### Extract intermediate

The most common, highest-leverage refactor. A `fct_orders` mart that joins six tables and pivots becomes:

```
fct_orders          → small, clean: joins int_ models with renames
├── int_orders__joined_with_items
├── int_orders__pivoted_addresses
└── int_users__deduplicated
```

Mechanics:

1. Identify a coherent CTE in the bloated model.
2. Move it to a new file in `models/intermediate/<area>/int_<entity>__<verb>.sql`.
3. Replace the CTE in the original with a `ref()` to the new model.
4. Materialize the intermediate as `ephemeral` initially. Promote to `view` if it's referenced 3+ times or you need to inspect it; promote to `table` if it's heavy and reused.

### Promote a repeated CTE to a macro

If the same SQL fragment appears in 3+ models — a date filter, a window-function pattern, an audit-fields injection — extract it to a macro. See the `macros` skill.

### Split a wide model by domain

A `dim_customers` with 80 columns spanning identity, billing, marketing, and engagement is doing too much. Split into:

- `dim_customers` — identity (id, name, email, country, signup_date).
- `dim_customers__billing` — billing-specific.
- `dim_customers__engagement` — engagement-specific.

Downstream consumers join on `customer_id`. Each domain table can be tested and refreshed independently.

### Fix layer violations

If a `stg_` is doing joins, that logic belongs in `int_`. If an `int_` is exposed to BI, either rename it to `mart_<entity>` or build a thin mart on top.

```
Before:                  After:
stg_orders_enriched      stg_shopify__orders          (column renames only)
                         int_orders__enriched         (joins / enrichment)
                         fct_orders                   (BI surface, materialized as table)
```

### Replace `dbt_utils.surrogate_key` over a wide composite

A surrogate key over 8 columns is brittle: any column change rebuilds every downstream row. Often the right fix is to nominate a smaller composite (or use the natural key directly).

### Replace SQL-level dedup with `dbt_utils.deduplicate`

```sql
-- Before
qualify row_number() over (partition by user_id order by updated_at desc) = 1

-- After
{{ dbt_utils.deduplicate(
    relation=ref('stg_users'),
    partition_by='user_id',
    order_by='updated_at desc'
) }}
```

The macro emits adapter-specific SQL. Same intent, portable.

### Convert long subquery chains to CTEs

```sql
-- Before
select * from (select * from (select * from raw.orders where ...) ...) ...

-- After
with base as (
    select * from raw.orders where ...
),
filtered as (
    select * from base where ...
),
final as (
    select * from filtered
)
select * from final
```

Reads top-to-bottom, easier to debug, easier to add steps.

## The equivalence-check workflow

Refactoring without equivalence checking is throwing changes over the wall. The workflow:

### 1. Build both versions side-by-side

Materialize the old version into a `_legacy` schema and the new version into the normal target.

```bash
dbt run --select fct_orders --target dev_legacy   # old version
dbt run --select fct_orders --target dev          # new version
```

### 2. Run a row-count check

```sql
select 'old' as version, count(*) as row_count from dev_legacy.fct_orders
union all
select 'new' as version, count(*) as row_count from dev.fct_orders
```

If counts differ, the refactor changed semantics. Stop.

### 3. Run a column-by-column diff

```sql
{{ audit_helper.compare_relations(
    a_relation=ref('fct_orders'),
    b_relation=adapter.get_relation(database='dev_legacy', schema='marts', identifier='fct_orders'),
    primary_key='order_id'
) }}
```

The `audit_helper` package compares two relations row-by-row. Differences appear with the count and a sample.

### 4. Investigate every difference

A "harmless" difference (rounding, ordering, NULL handling) is still a difference. Either:

- Confirm the new behavior is correct and the old was wrong (write it up in the PR).
- Confirm the old behavior is correct and adjust the new model.

### 5. Test the new model with the old test suite

Existing tests should still pass on the refactored model. If they don't, either the tests were wrong or the refactor broke something.

## Anti-patterns

1. **Refactoring without an equivalence check.** Risk = certain.
2. **Refactoring and adding features in the same PR.** Now any equivalence diff is ambiguous: is it the refactor or the new feature?
3. **Refactoring just to use a fancier macro.** If the old code is readable and right, leave it.
4. **Splitting a model into intermediates that are only used by that one model.** Adds files without adding value. Splits should serve a real reuse or comprehension goal.
5. **Renaming a model in a refactor.** Renames are *separate* PRs, paired with downstream coordination.

## A worked example: 200-line `fct_orders`

A typical bloated mart:

```sql
{{ config(materialized='table') }}
with raw_orders as (
    select * from {{ source('shopify', 'orders') }}
),
raw_items as (
    select * from {{ source('shopify', 'order_items') }}
),
raw_customers as (
    select * from {{ source('shopify', 'customers') }}
),
-- 30 lines of cleaning
-- 40 lines of joining
-- 50 lines of pivots and aggregations
-- 30 lines of derived metrics
-- final select with 60 columns
...
```

The refactor:

1. Move source pulls to `stg_shopify__orders`, `stg_shopify__order_items`, `stg_shopify__customers`. Each is 10–20 lines, view-materialized.
2. Move the joins to `int_orders__joined_with_items`. Ephemeral.
3. Move the pivot to `int_orders__pivoted_addresses`. Ephemeral.
4. `fct_orders` becomes ~30 lines: pull from the intermediates, derive a few final columns, project the final shape.
5. Tests follow: PK + FK tests on `fct_orders`, plus the interesting checks on the intermediates.

After equivalence checks pass, the original mart is replaced atomically.

## Additional resources

- `references/patterns.md` — every refactor pattern catalogued, with before/after examples.
- `references/anti-patterns.md` — common bad refactors and what to do instead.
- `references/equivalence-checks.md` — `audit_helper` recipes, custom diff queries, edge cases.
