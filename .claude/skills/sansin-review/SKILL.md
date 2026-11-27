---
name: review
description: >
  Review dbt pull requests for incremental safety, naming, test coverage, lineage impact, materialization fit, and
  documentation completeness. Use when the user asks to "review this dbt PR", "check this model before I merge",
  "review my dbt changes", "audit this incremental model", "is this PR safe?", or pastes a dbt diff.
metadata:
  version: "0.1.0"
---

# Review a dbt Pull Request

A dbt PR review is not a generic SQL review. The risk surface is different: silent data corruption, downstream breakage via lineage, cost regressions, and tests that pass for the wrong reasons. Use this checklist in order — most issues surface at the first three sections.

## Step 1: Understand what changed

Before reading the SQL, list:

1. **Models added.** What layer (staging/intermediate/marts)? What grain?
2. **Models modified.** What's the nature of the change (logic, materialization, schema)?
3. **Models deleted or renamed.** What downstream models or exposures depend on them?
4. **Tests added or removed.** Removals are red flags unless justified.
5. **Source or schema changes.** Are there new sources, new columns, removed columns?
6. **`dbt_project.yml` changes.** Defaults moving affects every model in the path.

Run `dbt ls --select state:modified+ --resource-type model` mentally (or actually, in slim CI) — the *downstream* set is what to inspect for breakage.

## Step 2: Check for high-severity risks

These are the issues that ship bad data to production. Treat them as blocking.

### Incremental safety

If the PR adds or modifies an incremental model, verify:

- `unique_key` is genuinely unique. If you can't tell, the PR must add a `unique` test on `unique_key`.
- The incremental filter has an explicit lookback window for late-arriving data, OR uses `microbatch`.
- `on_schema_change` is set (`append_new_columns` or `fail`, never `ignore`).
- A `--full-refresh` test was run by the author. (Ask if not stated in the PR description.)
- The model has a back-out plan if production diverges from a full-refresh build.

### Materialization changes

Switching from `view` → `table` or `table` → `incremental` changes both cost and correctness. Verify:

- The new materialization is justified by either runtime data or query-volume data, not aesthetics.
- For `view` → `incremental` in particular, intermediate `table` was considered first.
- The schema for the materialized object is the right one (don't materialize into the source schema by accident).

### Test coverage on the changed surface

For every new or modified mart-layer model:

- Primary key has `unique` + `not_null`.
- Foreign keys have `relationships` + `not_null`.
- Volume sanity test (row count between X and Y).
- Categorical columns with bounded values have `accepted_values`.

For every staging model:

- Primary key has `unique` + `not_null`.

If tests were *removed*, the PR must explain why.

### Lineage impact

Any time a column is dropped, renamed, or changes type:

- Is there a downstream consumer? (Search exposures and downstream models.)
- Have those consumers been updated in the same PR or coordinated separately?
- Is there a deprecation period, or is this a breaking change?

A column rename without coordination is the most common cause of broken dashboards.

## Step 3: Check for medium-severity risks

These cause friction or future debt but rarely break production immediately.

### Naming

- Staging: `stg_<source>__<entity>`. Source name and entity name must match upstream conventions.
- Intermediate: `int_<entity>__<verb>`. The verb is required.
- Marts: `fct_<entity>` or `dim_<entity>`. No `mart_` prefix; the directory establishes that.
- Columns: `<entity>_id` for IDs, `_at` for timestamps, `is_` for booleans, `_usd` for currency.
- Files match model names exactly.

### Layering violations

- Is a staging model doing joins or aggregations? It shouldn't.
- Is an intermediate model exposed in the docs as a mart? It shouldn't.
- Does a mart `ref()` a source directly? It shouldn't — it should `ref()` a staging or intermediate.

### Documentation

- Every new mart-layer model has a description.
- Every new mart-layer column has a description.
- New low-cardinality columns reference a `doc()` block where the values matter.
- Exposures exist for any new BI/ML/app consumer.

### Style

- Lowercase keywords, trailing commas, one column per line.
- CTE-based structure with `select * from <last_cte>` at the bottom.
- No `select *` in `final` selects of marts (column lists must be explicit).
- No commented-out blocks.

## Step 4: Check for cost regressions

- Is a model that was a `view` now a `table` without justification? Storage and compute cost increased.
- Did a wide `select *` slip into a mart that had explicit columns?
- Was a `dbt_utils.star(except=[...])` replaced with `select *` (drop the column hygiene)?
- Did the model gain a `dbt_utils.surrogate_key` over many columns when a smaller composite key would do?
- For Snowflake/Databricks: was a clustering key changed in a way that could regress query performance?
- For BigQuery: was the partition or partition expiration changed?

If any of these, ask the author for evidence (cost dashboard or a profiled query).

## Step 5: Run the artifacts

If you have access:

```bash
dbt parse                        # validates YAML and Jinja
dbt compile --select state:modified+
dbt build --select state:modified+
dbt test --select state:modified+
```

Slim CI should already do these. If it doesn't, that's a separate (high-priority) PR to file.

## Output format

Structure the review in three sections:

```
## Blocking issues
1. <file:line> — <issue> — <suggested fix>

## Suggestions (non-blocking)
1. <file:line> — <issue> — <suggested fix>

## Looks good
- <what's well-done that you want the author to keep doing>
```

The "looks good" section is not optional. It's how you reinforce conventions and avoid the review feeling adversarial.

## Common reviewer failure modes

1. **Approving without checking the lineage.** The PR looks clean; six dashboards break the next morning. Always check downstream.
2. **Demanding tests that don't add signal.** A `not_null` on every column of a staging model is noise. Be selective.
3. **Style nits in a logic-heavy PR.** Use a linter (sqlfluff, sqlfmt) so style isn't a human review topic.
4. **Approving an incremental model without asking about backfill behavior.** Always ask.
5. **Missing the `dbt_project.yml` diff.** A one-line change there can affect the entire project.

## Additional resources

- `references/checklist.md` — printable checklist version of this skill.
- `references/common-issues.md` — recurring issues in dbt PRs with examples and fixes.
- `references/incremental-review.md` — focused checklist for incremental model PRs.
