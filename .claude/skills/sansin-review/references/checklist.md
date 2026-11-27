# dbt PR Review Checklist

Use this as a pass/fail checklist on every dbt PR. The first three sections are blocking. The rest are suggestions unless the project has elevated them to required.

## Blocking — incremental and materialization

- [ ] If incremental: `unique_key` is genuinely unique (verified by a `unique` test on the model).
- [ ] If incremental: `on_schema_change` is set to `append_new_columns` or `fail`, never `ignore`.
- [ ] If incremental: there is a lookback window or `microbatch` is used; no naive `where x > max(x)`.
- [ ] If incremental: the author confirmed `dbt run --full-refresh` succeeds.
- [ ] Materialization changes (view↔table↔incremental) are justified by data, not aesthetic preference.
- [ ] Targeting the right schema (no accidental write to `marts` from a feature branch).

## Blocking — lineage impact

- [ ] No column dropped, renamed, or retyped without coordinating with downstream consumers.
- [ ] If a model is renamed: every `ref()` is updated in the same PR.
- [ ] If a model is deleted: every downstream is updated or deleted in the same PR.
- [ ] Exposures listed for any new BI/ML/app consumer.

## Blocking — test coverage on changed models

- [ ] Every changed mart has `unique` + `not_null` on the primary key.
- [ ] Every changed mart has `relationships` + `not_null` on each foreign key.
- [ ] Every changed staging model has `unique` + `not_null` on the natural key.
- [ ] No tests removed without justification in the PR description.
- [ ] No tests demoted from `error` to `warn` without justification.

## Suggestions — naming

- [ ] Staging models named `stg_<source>__<entity>`.
- [ ] Intermediate models named `int_<entity>__<verb>`.
- [ ] Mart models named `fct_<entity>` or `dim_<entity>`.
- [ ] Columns follow conventions: `_id`, `_at`, `_date`, `is_`, `_usd`.
- [ ] No source-system prefix on marts.

## Suggestions — layering

- [ ] Staging models have no joins, no aggregations, no window functions (except dedup).
- [ ] Intermediate models named with a verb describing what they do.
- [ ] Marts pull from staging or intermediate, never directly from `source()`.
- [ ] No fact-on-fact dependencies (a mart `ref()`-ing another mart is suspicious).

## Suggestions — documentation

- [ ] Every new mart has a description.
- [ ] Every new mart column has a description.
- [ ] Reused descriptions are extracted to doc blocks.
- [ ] Owner / SLA / classification metadata in `meta:` if the project uses it.

## Suggestions — style

- [ ] Lowercase keywords.
- [ ] Trailing commas at end of line.
- [ ] One column per line in `select`.
- [ ] Final `select * from <last_cte>` — no inline final logic.
- [ ] No `select *` in mart final selects.
- [ ] CTEs flow top-to-bottom (no jumping back to earlier CTEs).
- [ ] No commented-out blocks.

## Suggestions — cost

- [ ] No unjustified view→table conversion.
- [ ] No `dbt_utils.star(except=[...])` replaced by `select *`.
- [ ] Clustering / partitioning changes have a measurement attached.
- [ ] No regression in row count or runtime versus the baseline (when measurable).

## Suggestions — quality of life

- [ ] PR description explains the *why*, not just the *what*.
- [ ] Screenshot of `dbt build` and `dbt test` output (or CI link) attached.
- [ ] If equivalence-checking a refactor, the diff is summarized in the PR.
- [ ] Singular tests are named `assert_<invariant>.sql`, not generic names.

## What "looks good" entries to call out

A good review reinforces what's working. Examples worth noting in the "looks good" section:

- A new singular test that captures a domain invariant.
- A useful intermediate model extraction.
- Clear column descriptions on a new mart.
- A regression test added alongside a bug fix.
- Removal of a stale or duplicated model.

The "looks good" comments matter as much as the blocking issues. They shape what gets repeated.

## Common comment templates

For incremental safety:

> "The lookback window here is `interval '1 day'`, but I see updates landing 2-3 days late in the source freshness checks. Can you widen the window to `interval '5 days'` or move to microbatch?"

For lineage impact:

> "Renaming `gross_amount` to `gross_revenue_usd` is a breaking change for the `executive_revenue_dashboard` exposure. Either keep both columns for a deprecation period or coordinate with the dashboard owner."

For test coverage:

> "This mart doesn't have a `unique` test on `order_id`. Given it's the primary key and the upstream incremental model can theoretically merge duplicates if the unique key drifts, please add the test."

For materialization:

> "Switching this from view to table — what's the trigger? Is the downstream BI query slow, or is this defensive? If it's defensive, I'd lean toward keeping it as view until we have evidence."

Direct, specific, and includes the "fix" — that's the bar.
