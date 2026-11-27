---
name: ci-cd
description: >
  Configure CI/CD for a dbt project — slim CI with state:modified, deferral, pre-commit hooks, blue/green deploys,
  and safe production releases. Use when the user asks to "set up CI for dbt", "make CI faster", "use slim CI",
  "set up deferral", "configure GitHub Actions for dbt", "do a blue/green deploy", "set up pre-commit", or wants
  to gate dbt PRs before merge.
metadata:
  version: "0.1.0"
---

# Configure dbt CI/CD

Mature dbt projects have three things in their pipeline: a fast PR gate, a reliable deploy, and a clear rollback. The path to getting there is incremental — don't try to land all of this on day one.

## The four-stage maturity ladder

| Stage | What it does | Effort |
|---|---|---|
| 1 | Pre-commit + linting locally | hours |
| 2 | Run + test on PR (full project) | a day |
| 3 | Slim CI: `state:modified+` with deferral | days |
| 4 | Blue/green production deploy with safe rollback | weeks |

Most projects should target stage 3. Stage 4 only earns its complexity when you have a true SLA on dbt outputs.

## Stage 1: Local hygiene with pre-commit

Add `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/dbt-checkpoint/dbt-checkpoint
    rev: v2.0.5
    hooks:
      - id: dbt-parse
      - id: check-model-has-properties-file
      - id: check-model-has-tests
      - id: check-script-has-no-table-name
  - repo: https://github.com/sqlfluff/sqlfluff
    rev: 3.0.0
    hooks:
      - id: sqlfluff-lint
        additional_dependencies: ['sqlfluff-templater-dbt']
```

What this catches:

- `dbt-parse` — YAML and Jinja errors before pushing.
- `check-model-has-properties-file` — every model has a YAML entry.
- `check-model-has-tests` — every model has at least one test.
- `check-script-has-no-table-name` — `from raw.foo` instead of `{{ source('raw','foo') }}`.
- `sqlfluff-lint` — style enforcement.

Run `pre-commit install` once to wire it into git. Pre-commit failures don't block CI; they just stop bad commits at the source.

## Stage 2: PR gate — run + test the full project

GitHub Actions example:

```yaml
# .github/workflows/dbt-ci.yml
name: dbt-ci
on:
  pull_request:
    paths: ['**.sql', '**.yml', '**.yaml', 'dbt_project.yml']

jobs:
  build:
    runs-on: ubuntu-latest
    env:
      DBT_PROFILES_DIR: ${{ github.workspace }}/.ci
      DBT_TARGET: ci
      SNOWFLAKE_ACCOUNT: ${{ secrets.SNOWFLAKE_ACCOUNT }}
      SNOWFLAKE_USER: ${{ secrets.SNOWFLAKE_USER }}
      SNOWFLAKE_PASSWORD: ${{ secrets.SNOWFLAKE_PASSWORD }}
      SNOWFLAKE_ROLE: ${{ secrets.SNOWFLAKE_ROLE }}
      SNOWFLAKE_WAREHOUSE: ${{ secrets.SNOWFLAKE_WAREHOUSE }}
      DBT_CI_SCHEMA: dbt_pr_${{ github.event.pull_request.number }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install dbt-core dbt-snowflake
      - run: dbt deps
      - run: dbt parse
      - run: dbt build --target ci
      - if: always()
        run: dbt run-operation drop_pr_schema --args "{schema: $DBT_CI_SCHEMA}"
```

Notes:

- Each PR builds into its own ephemeral schema (`DBT_CI_SCHEMA`), so concurrent PRs don't collide.
- `dbt build` does run + test in DAG order with proper failure handling.
- The cleanup step drops the PR schema — without it, the warehouse fills with abandoned schemas.

## Stage 3: Slim CI with `state:modified+` and deferral

Full-project builds get expensive on big projects. Slim CI builds only the changed models and tests.

### How it works

- **`state:modified`**: dbt diffs the current PR's manifest against a "production" manifest stored as a build artifact.
- **`+` selector**: includes downstream models so you build through to whatever's affected.
- **Deferral**: models the PR doesn't change are read from production, so the slim build still has a complete DAG.

```bash
dbt build \
  --select state:modified+ \
  --defer \
  --state ./prod-manifest \
  --target ci
```

### Wiring it up

1. **Save a production manifest.** After every successful production run, upload `target/manifest.json` to a known location (S3, GCS, GitHub artifacts).
2. **Download it in CI.** Before running `dbt build`, fetch the latest production manifest into `./prod-manifest`.
3. **Use `--defer --state ./prod-manifest`**. Models not changed by the PR resolve to production tables.
4. **Use `state:modified+`**. Build only the changed surface.

```yaml
# .github/workflows/dbt-slim-ci.yml — modified relevant section
- name: Download production manifest
  run: aws s3 cp s3://my-dbt-artifacts/prod-manifest/manifest.json ./prod-manifest/manifest.json

- name: Slim build
  run: |
    dbt deps
    dbt build \
      --select state:modified+ \
      --defer \
      --state ./prod-manifest \
      --target ci
```

The first time slim CI runs, it'll fail until production has produced its first manifest. After that, every PR is fast.

## Stage 4: Blue/green production deploy

For projects where any production table being broken or stale is a P1, run two parallel deployments:

- **Blue**: the current production schema. Live, served to consumers.
- **Green**: a new schema being built from the merged commit.

The deploy:

1. Run `dbt build` against the green schema.
2. Run a validation suite (extra tests, equivalence checks against blue).
3. If green passes, swap blue → green via a metadata operation:
   - Snowflake: `alter schema marts_blue rename to marts_archive_<timestamp>; alter schema marts_green rename to marts;`
   - BigQuery: rename datasets via the API.
   - Databricks: rename schemas via Unity Catalog.
4. If green fails validation, leave blue serving and alert.

This pattern requires:

- Generated schemas, not hardcoded.
- Consumers (BI tools) using the alias `marts`, not the underlying physical name.
- An automation layer for the swap.

It's significant infrastructure. Most teams don't need it; the ones that do should treat it as a real engineering project.

## What CI should always check

Regardless of stage, every PR should pass:

1. **Parse**: `dbt parse` — YAML + Jinja valid.
2. **Build**: `dbt build` — models run, tests pass, in DAG order.
3. **Lint**: `sqlfluff` or equivalent.
4. **Project structure**: `dbt-project-evaluator` for layering, naming, missing tests.
5. **Manifest comparison** (optional): a diff of `manifest.json` against main, surfacing new exposures, removed columns, changed materializations. Useful as a PR comment.

## Production cadence

A common dbt project schedule:

- **Hourly**: incremental models with high freshness needs (operational dashboards).
- **Daily (overnight)**: full-build of everything else, including snapshots.
- **On-demand**: backfills, full-refresh runs (manually triggered, often via a `workflow_dispatch` GitHub Action).

```yaml
# .github/workflows/dbt-prod.yml
on:
  schedule:
    - cron: '0 * * * *'      # hourly
  workflow_dispatch:          # also manual
```

The hourly job runs `dbt build --select tag:hourly` (mark hourly models with `tags: ['hourly']`). The nightly job runs `dbt build`. The on-demand job accepts a `select` parameter.

## Rollback

A rollback strategy is part of the deploy. Options:

- **Revert the commit and redeploy.** Works if the previous build's outputs are still in the warehouse.
- **`dbt run --full-refresh --select <model>`** at the previous SHA. Slow but reliable.
- **Restore from a zero-copy clone** (Snowflake, BigQuery, Databricks) — keep a clone of yesterday's `marts` schema, swap on incident.
- **Replay from snapshots** — for snapshot tables, this is straightforward; for incrementals, you may need full-refresh.

Document the rollback path before you need it. Pages of postmortems start with "we didn't know how to revert."

## Common mistakes

1. **No PR schema isolation.** Two PRs build into `dbt_pr` and clobber each other.
2. **Slim CI without a fresh production manifest.** Stale manifest → wrong deferral → confusing failures.
3. **CI builds production data.** Always use a separate target/role/database. Never let a PR write to `marts`.
4. **No cleanup of CI schemas.** Warehouse fills up; cost balloons.
5. **Long CI runs that miss the point.** If CI takes 30 minutes, no one waits for it. Slim CI exists for a reason.
6. **Storing credentials in the profile committed to the repo.** Secrets go in environment variables / secret manager, profiles use `{{ env_var('FOO') }}`.

## Additional resources

- `references/github-actions.md` — full GitHub Actions templates for slim CI, prod runs, scheduled builds.
- `references/slim-ci.md` — `state:modified+` and `--defer` deep dive, including the gotchas around manifest age.
- `references/deferral.md` — how `--defer` actually works under the hood, and what it does not handle.
- `references/blue-green.md` — full blue/green pattern with adapter-specific implementations.
- `references/pre-commit.md` — a complete pre-commit configuration with hooks for every common need.
