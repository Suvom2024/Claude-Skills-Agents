---
name: migrate
description: >
  Migrate raw SQL, stored procedures, and legacy ETL pipelines into dbt — sequence the work, keep both systems
  running during transition, validate equivalence, and decommission safely. Use when the user asks to "migrate to
  dbt", "port stored procedures", "rewrite this ETL in dbt", "move from Airflow SQL to dbt", "convert this
  SSIS / Informatica / Talend to dbt", or is planning a legacy modernization.
metadata:
  version: "0.1.0"
---

# Migrate to dbt

Migrating an existing transformation layer to dbt is mostly a sequencing problem, not a SQL problem. The SQL is usually translatable. The hard parts are: keeping production correct during the transition, validating equivalence model-by-model, and convincing stakeholders to actually decommission the legacy system. This skill covers the sequencing.

## Phase 1: Inventory

Before writing any dbt SQL, build a list of everything in the legacy system:

| Asset | Count | Owner | Downstream consumers | Complexity (S/M/L) | Notes |
|---|---|---|---|---|---|
| Stored proc `sp_load_orders` | 1 | analytics | Finance dashboards | M | runs hourly, multi-step |
| ETL job `daily_users_etl` | 1 | data-eng | ML feature store | L | uses temp tables |
| Raw SQL view `v_revenue` | 1 | analytics | Tableau | S | single statement |
| Airflow DAG `customer_360` | 1 | data-eng | Reverse-ETL | L | 12 SQL tasks |

For each entry, capture:

- **Inputs**: source tables/files.
- **Outputs**: target tables/views the consumer reads.
- **Business logic**: 1–2 sentences in plain English.
- **Cadence**: hourly, daily, ad hoc.
- **Dependencies**: what runs before, what runs after.
- **Tests**: any existing data-quality checks (probably none — that's why you're migrating).

The inventory is the migration plan. Without it, you'll miss assets.

## Phase 2: Sequence the work

Order the migration by these factors, in this priority:

1. **Highest risk, highest leverage first.** A flaky stored proc with no tests, feeding the executive dashboard, is the right thing to migrate first — even though it's scary. Quick wins on low-stakes assets don't move the needle.
2. **Leaf nodes before roots.** Migrate sources first, then staging-equivalent transforms, then marts. Lineage flows up; fewest dependencies migrate first.
3. **Independent groups in parallel.** If `customer_360` and `revenue` don't share inputs, they can be migrated by different people simultaneously.
4. **Deprecate after, not during.** Keep the legacy job running until the dbt version has been live for two full cycles without divergence.

Avoid:

- Big-bang migrations. They almost always slip and become hybrid forever.
- Migrating the simplest assets first and saving the hard ones for "later" — "later" never comes.
- Migrating without an exit criteria ("we'll keep both running for now"). Without a deadline, the legacy system never dies.

## Phase 3: Stand up dbt next to legacy

Set up the dbt project per the `init-project` skill. Conventions specific to migrations:

- Land legacy outputs as **sources** in dbt — even though they're not "raw". This lets dbt models read the legacy outputs while you migrate, before flipping consumers over.
- Use a clearly-named schema for migration artifacts: `dbt_migration_staging`, `dbt_migration_marts`. Once decommission completes, rename to `staging`, `marts`.
- Keep the legacy system writing to its current locations. Dbt writes to its own. Consumers read from one place; we'll switch them later.

## Phase 4: Translate, model-by-model

For each legacy asset:

### 4.1: Translate the SQL

Common translations:

| Legacy pattern | dbt equivalent |
|---|---|
| `INSERT INTO target SELECT ...` | `{{ config(materialized='incremental') }}` model |
| Stored proc with CURSOR loops | Set-based SQL — almost always achievable |
| Temp table `#temp_x` | A CTE in the same model, or an `int_` model if reused |
| Stored proc parameters | Jinja vars (`{{ var('start_date') }}`) |
| `MERGE ... WHEN MATCHED` | `incremental` with `merge` strategy |
| Multi-step ETL (5 sequential tasks) | A chain of models with `ref()` |
| Truncate-and-load | `materialized='table'` |
| Slowly-changing-dim handling | dbt snapshot |

### 4.2: Compare outputs

This is non-negotiable. Build the dbt model, point it at the same inputs the legacy job uses, and compare:

```sql
{{ audit_helper.compare_relations(
    a_relation=ref('fct_revenue'),
    b_relation=adapter.get_relation(database='legacy', schema='reporting', identifier='revenue'),
    primary_key='revenue_id'
) }}
```

Expect non-zero diffs the first time. Common causes:

- **Time zone differences** — legacy uses local TZ, dbt uses UTC.
- **NULL handling** — legacy treats `NULL = NULL` as true (some platforms), dbt treats it as `NULL`.
- **Float vs decimal** — legacy may have implicit casts; dbt is stricter.
- **Sort order** — legacy queries return rows in insertion order; warehouses don't guarantee that.
- **Late-arriving data** — legacy ran at a different time than the dbt build.

Resolve every diff. Document each: was the legacy right and dbt needs to match, or was the legacy wrong and dbt is the new truth?

### 4.3: Run side-by-side

Once equivalence checks pass, schedule the dbt model on the same cadence as the legacy job. Compare daily outputs for at least one full cycle (often 2–4 weeks for monthly metrics).

### 4.4: Add tests

Now that you have a known-good output and a translation, add real tests. The legacy job had none; this is the upgrade.

### 4.5: Cut consumers over

Update each downstream consumer (dashboards, reverse-ETL, ML jobs) to read from the dbt-built table, not the legacy one. Either point at the new location or rename the dbt schema/table to match the legacy name.

### 4.6: Decommission

After two full cycles of dbt-only operation:

- Disable the legacy job.
- Wait one cycle.
- Drop the legacy tables.

The "wait one cycle" step is the safety net — if a forgotten consumer surfaces, you still have time to roll back.

## Migrating specific systems

### Stored procedures

The hardest case if the proc has loops, dynamic SQL, or transactional logic. Most of the time, the proc can be expressed in set-based SQL, but the rewrite requires understanding *why* the proc was written procedurally. Often the original author was new to SQL or was working around an old database limitation.

For procs that genuinely need procedural logic (multi-statement transactions with rollback), consider keeping them outside dbt and treating their outputs as sources.

### Airflow / Dagster / Prefect SQL tasks

These are the easiest. Each SQL task becomes a dbt model. Inter-task dependencies become `ref()`s. The orchestrator continues to run dbt — `dbt run` becomes a single task instead of N tasks.

### SSIS / Informatica / Talend / Matillion

GUI-based ETL tools represent transformations as graphs of components. Translate component-by-component:

- Source → dbt source.
- Lookup component → join in a model.
- Aggregator → `group by` in a model.
- Conditional split → multiple downstream models or `case` in one model.
- Slowly changing dimension component → dbt snapshot.
- Sequence container → DAG order in dbt (handled by `ref()`).

The big migration win: dbt models live in git. SSIS packages live in proprietary XML. The maintainability difference is large.

### dbt-from-dbt (re-architecting an existing dbt project)

If the project is already in dbt but is a mess, "migration" is really refactoring. Use the `refactor` skill.

## Estimating the work

Rough rules of thumb for an experienced engineer:

- **Simple SQL view → dbt model**: 30 minutes.
- **Stored proc, set-based, no loops**: 2–4 hours.
- **Stored proc, with loops, requiring redesign**: 1–3 days.
- **Multi-task ETL (5–10 tasks)**: 3–5 days.
- **Full project migration (50–200 legacy assets)**: 3–6 months for one engineer, faster with parallelism.

Add 50% for equivalence-check resolution if the legacy system has been touched by many hands.

## Anti-patterns

1. **Translating SQL literally and shipping.** Legacy SQL often has dead branches, defunct columns, wrong joins that no one noticed. Read it; refactor as you migrate.
2. **Migrating without consumers' knowledge.** They will change tools or column expectations behind your back.
3. **Skipping the side-by-side period.** Equivalence checks at one point in time don't catch operational drift.
4. **Letting "legacy + dbt" be the permanent state.** This doubles maintenance and confuses ownership. Set a hard deadline.
5. **Treating the migration as pure technical work.** The hardest part is stakeholder alignment: who owns what, who validates what, when do we decommission.

## Additional resources

- `references/legacy-sql.md` — translation patterns for common legacy SQL idioms.
- `references/stored-procs.md` — strategies for procedural code: when to translate, when to wrap, when to keep.
- `references/etl-tools.md` — migration playbooks for SSIS, Informatica, Matillion, and Airflow SQL.
- `references/equivalence-validation.md` — `audit_helper`, custom diff queries, time-windowed comparisons, statistical sampling.
- `references/decommission.md` — checklists for safely retiring legacy systems.
