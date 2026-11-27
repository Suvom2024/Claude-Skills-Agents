# Refactor Patterns

Concrete refactor recipes, organized by the symptom that triggers each one. Apply when you see the symptom; never as preventive maintenance.

## Symptom: One model is over 200 lines

### Pattern: Extract intermediates by responsibility

Identify CTEs that have a single coherent purpose. Move each to its own intermediate model.

Before:

```sql
-- 250 lines, doing 5 things
with raw_orders as (...),
     cleaned_orders as (...),
     order_items as (...),
     items_aggregated as (...),
     customer_data as (...),
     joined_with_customers as (...),
     final as (...)
select * from final
```

After:

```
stg_shopify__orders.sql               -- (raw_orders + cleaned_orders)
stg_shopify__order_items.sql          -- (order_items)
int_orders__items_aggregated.sql       -- (items_aggregated)
stg_shopify__customers.sql             -- (customer_data)
fct_orders.sql                         -- (joined_with_customers + final)
```

Each model is now 20–50 lines with one clear job.

## Symptom: Same SQL appearing in multiple models

### Pattern: Promote to intermediate or macro

If the duplicated SQL is a join or aggregation: extract to an intermediate model.

If it's a SQL fragment (a date filter, a casting block, a window function): extract to a macro.

```sql
-- macros/last_n_days.sql
{% macro last_n_days(n, column='event_at') %}
    {{ column }} >= dateadd('day', -{{ n }}, current_date)
{% endmacro %}
```

Use:

```sql
where {{ last_n_days(30) }}
```

Threshold for extraction: 3 occurrences. 1 or 2 — leave inline; the macro adds indirection without payoff.

## Symptom: A staging model is doing joins or aggregations

### Pattern: Move logic to intermediate

Staging is for renames + casts only. If a staging model has a `join`, that logic belongs in `int_`.

Before:

```sql
-- stg_shopify__orders_with_customers.sql
select o.*, c.email
from {{ source('shopify', 'orders') }} o
left join {{ source('shopify', 'customers') }} c on c.id = o.customer_id
```

After:

```sql
-- stg_shopify__orders.sql (renames only)
select id as order_id, customer as customer_id, ... from {{ source('shopify', 'orders') }}

-- stg_shopify__customers.sql (renames only)
select id as customer_id, email, ... from {{ source('shopify', 'customers') }}

-- int_orders__with_customers.sql (the join)
select o.*, c.email
from {{ ref('stg_shopify__orders') }} o
left join {{ ref('stg_shopify__customers') }} c on c.customer_id = o.customer_id
```

The layering is now correct.

## Symptom: An intermediate model is exposed to BI

### Pattern: Promote to mart, or add a thin mart wrapper

Either:

- Rename `int_<x>` to `fct_<x>` or `dim_<x>` and move it to `models/marts/`. Update all `ref()`s.
- Or, build a thin mart on top of the intermediate that just re-projects the columns. This adds a layer of indirection but keeps the intermediate's role internal.

Choice depends on whether you want one source of truth (rename) or a stable contract layer (thin mart).

## Symptom: Mart is a thin shell over an intermediate

If `fct_orders` is just `select * from int_orders__joined`, eliminate the intermediate and inline its logic in the mart. The intermediate adds no value.

This is the inverse of "extract intermediate" — sometimes intermediates accumulate without justification.

## Symptom: 80-column wide mart with mixed concerns

### Pattern: Split by domain

A `dim_customers` with identity, billing, marketing, engagement columns is doing 4 things. Split:

- `dim_customers` — identity (id, name, email, country, signup date, lifecycle status).
- `dim_customers__billing` — billing-specific.
- `dim_customers__marketing` — marketing attribution and consents.
- `dim_customers__engagement` — engagement metrics.

Downstream consumers join when they need multiple domains. Each table can be tested and refreshed independently.

## Symptom: Long subquery chains

### Pattern: Replace with CTEs

Subqueries in `from` and `where` clauses are hard to read and debug. Convert:

Before:

```sql
select * from (
    select customer_id, sum(amount) as total
    from (
        select customer_id, amount
        from orders
        where status = 'paid'
    )
    group by customer_id
)
```

After:

```sql
with paid_orders as (
    select customer_id, amount
    from {{ ref('stg_orders') }}
    where status = 'paid'
),
customer_totals as (
    select customer_id, sum(amount) as total
    from paid_orders
    group by customer_id
)
select * from customer_totals
```

Reads top to bottom. Can be debugged by selecting from any intermediate CTE.

## Symptom: Duplicate row issue surfacing late

### Pattern: Add explicit dedup at the staging boundary

If a join is fanning out unexpectedly, the source probably has duplicates. Add dedup at the staging layer (the boundary), not in every downstream model that hits the issue.

```sql
-- stg_shopify__customers.sql
select * from (
    select
        *,
        row_number() over (partition by id order by updated_at desc) as rn
    from {{ source('shopify', 'customers') }}
)
where rn = 1
```

Or use `dbt_utils.deduplicate`:

```sql
{{ dbt_utils.deduplicate(
    relation=source('shopify', 'customers'),
    partition_by='id',
    order_by='updated_at desc'
) }}
```

Then add a `unique` test on the staging model to enforce the contract.

## Symptom: Surrogate key over many columns

### Pattern: Re-evaluate whether a smaller key works

`{{ dbt_utils.generate_surrogate_key(['col1', 'col2', 'col3', 'col4', 'col5', 'col6', 'col7']) }}` — every column added rebuilds every downstream row when its value changes.

Often, the natural key is `(col1, col2)` and the rest are just attributes. Use the natural composite as the unique key:

```yaml
- name: my_table
  tests:
    - dbt_utils.unique_combination_of_columns:
        combination_of_columns: ['col1', 'col2']
```

Saves churn on `col3`–`col7` changes.

## Symptom: Materialization choice is wrong

### Pattern: Re-pick based on the workload

- View queried by 50 dashboards → table.
- Table rebuilt fully on a 1B-row source → incremental.
- Long ephemeral chain → break with a view in the middle.
- Dynamic table that's not earning its keep → switch back to incremental.

See the `materializations` skill for the decision tree. Always justify the change with measurement.

## Symptom: Unstable downstream consumers

### Pattern: Stabilize the mart contract

If consumers are constantly breaking, the mart isn't stable. Options:

1. Treat the mart as a public API: column changes require deprecation.
2. Add column-level lineage tests (`dbt-project-evaluator`'s `fct_undocumented_models`, etc.).
3. Document the columns and their owners in `meta:`.
4. Add tests that assert the column set hasn't drifted.

## Symptom: Refactor scope creep

### Pattern: Refactor in small PRs, ship each separately

Each refactor PR should:

- Touch one model or one related set.
- Pass equivalence checks against the pre-refactor version.
- Ship without functional changes.

Batches of 5+ refactor changes are hard to review and hard to bisect when something breaks. Discipline: one logical change per PR.

## Symptom: Equivalence check fails

### Pattern: Investigate every diff

Don't ignore "it's just rounding" or "it's just NULL ordering". Every difference is either:

1. A bug the legacy version had — your refactor is right; document it.
2. A semantic change you introduced — fix the refactor.
3. A timing issue — both versions were built at different times. Re-build and re-diff.

Acceptable diffs are documented; unexamined diffs are bugs waiting to ship.

## Symptom: Renames break downstream

### Pattern: Two-PR rename

Rename in two PRs, not one:

- PR 1: add the new model with a clear name; have downstream consumers update to use it; old model still exists.
- PR 2: delete the old model after a deprecation period.

Single-PR renames are tempting but blow up when a downstream consumer wasn't updated.

## Anti-patterns to avoid

1. **Refactoring during an incident.** Add tests, fix the data; refactor later.
2. **Refactoring without measurement.** "It's cleaner now" is not a justification if it shipped breakage or cost regression.
3. **Refactoring + new features in the same PR.** Cannot bisect when something breaks.
4. **Refactoring to use a new package.** Adds complexity for no value if the existing approach works.
5. **Renaming for taste.** Naming inconsistencies are real but rare. Address through linting (`dbt-project-evaluator`), not point refactors.
