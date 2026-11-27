# GitHub Actions Templates for dbt

Working GitHub Actions workflows for the three most common dbt CI/CD scenarios. Adapt the secret names and adapter to your setup.

## Workflow 1: PR check (full project build)

Stage 2 maturity. Builds the full project on every PR.

```yaml
# .github/workflows/dbt-pr-check.yml
name: dbt-pr-check

on:
  pull_request:
    paths:
      - '**.sql'
      - '**.yml'
      - '**.yaml'
      - 'dbt_project.yml'
      - 'packages.yml'
      - 'profiles.yml'

concurrency:
  group: pr-${{ github.event.pull_request.number }}
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 30

    env:
      DBT_PROFILES_DIR: ${{ github.workspace }}/.ci
      DBT_TARGET: ci
      SNOWFLAKE_ACCOUNT: ${{ secrets.SNOWFLAKE_ACCOUNT }}
      SNOWFLAKE_USER: ${{ secrets.SNOWFLAKE_CI_USER }}
      SNOWFLAKE_PASSWORD: ${{ secrets.SNOWFLAKE_CI_PASSWORD }}
      SNOWFLAKE_ROLE: TRANSFORMER_CI
      SNOWFLAKE_WAREHOUSE: TRANSFORMING_CI_XS
      SNOWFLAKE_DATABASE: ANALYTICS_CI
      DBT_CI_SCHEMA: dbt_pr_${{ github.event.pull_request.number }}

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'

      - name: Install dbt
        run: |
          pip install --upgrade pip
          pip install dbt-core dbt-snowflake

      - name: Install packages
        run: dbt deps

      - name: Parse
        run: dbt parse

      - name: Build (run + test)
        run: dbt build --target ci --fail-fast

      - name: Drop PR schema
        if: always()
        run: |
          dbt run-operation drop_pr_schema \
            --args "{schema: $DBT_CI_SCHEMA}" \
            --target ci || true
```

The `drop_pr_schema` macro lives in `macros/`:

```sql
{% macro drop_pr_schema(schema) %}
    {% set sql -%}
        drop schema if exists {{ target.database }}.{{ schema }} cascade
    {%- endset %}
    {% do run_query(sql) %}
{% endmacro %}
```

## Workflow 2: Slim CI with state:modified+

Stage 3 maturity. Builds only the changed surface.

```yaml
# .github/workflows/dbt-slim-ci.yml
name: dbt-slim-ci

on:
  pull_request:
    paths:
      - '**.sql'
      - '**.yml'
      - '**.yaml'
      - 'dbt_project.yml'

concurrency:
  group: slim-${{ github.event.pull_request.number }}
  cancel-in-progress: true

jobs:
  slim-build:
    runs-on: ubuntu-latest
    timeout-minutes: 20

    env:
      DBT_PROFILES_DIR: ${{ github.workspace }}/.ci
      DBT_CI_SCHEMA: dbt_pr_${{ github.event.pull_request.number }}
      AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
      AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
      AWS_REGION: us-east-1
      # ... other secrets ...

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'

      - name: Install dbt
        run: pip install dbt-core dbt-snowflake

      - name: Install packages
        run: dbt deps

      - name: Download production manifest
        run: |
          mkdir -p prod-manifest
          aws s3 cp s3://my-dbt-artifacts/manifest/manifest.json \
            ./prod-manifest/manifest.json

      - name: Parse
        run: dbt parse

      - name: Slim build
        run: |
          dbt build \
            --select state:modified+ \
            --defer \
            --state ./prod-manifest \
            --target ci \
            --fail-fast

      - name: Drop PR schema
        if: always()
        run: |
          dbt run-operation drop_pr_schema \
            --args "{schema: $DBT_CI_SCHEMA}" \
            --target ci || true
```

The slim build needs a fresh production manifest. Workflow 3 below produces it.

## Workflow 3: Production run (scheduled)

Runs hourly for incremental models, nightly for full build, with manifest upload after.

```yaml
# .github/workflows/dbt-prod.yml
name: dbt-prod

on:
  schedule:
    - cron: '0 * * * *'         # hourly
    - cron: '0 4 * * *'         # nightly at 4am UTC
  workflow_dispatch:
    inputs:
      select:
        description: 'dbt select expression'
        default: ''
      full_refresh:
        description: 'Full refresh'
        type: boolean
        default: false

jobs:
  prod-run:
    runs-on: ubuntu-latest
    timeout-minutes: 120

    env:
      DBT_PROFILES_DIR: ${{ github.workspace }}/.ci
      DBT_TARGET: prod
      # ... prod secrets ...

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'

      - name: Install dbt
        run: pip install dbt-core dbt-snowflake

      - name: Install packages
        run: dbt deps

      - name: Determine selector
        id: selector
        run: |
          # If manually triggered with a selector, use it
          if [ -n "${{ github.event.inputs.select }}" ]; then
            echo "select=${{ github.event.inputs.select }}" >> $GITHUB_OUTPUT
          # Hourly: tag-based
          elif [ "${{ github.event.schedule }}" = "0 * * * *" ]; then
            echo "select=tag:hourly" >> $GITHUB_OUTPUT
          # Nightly: full project
          else
            echo "select=" >> $GITHUB_OUTPUT
          fi

      - name: Build
        run: |
          FULL_REFRESH_FLAG=""
          if [ "${{ github.event.inputs.full_refresh }}" = "true" ]; then
            FULL_REFRESH_FLAG="--full-refresh"
          fi
          dbt build ${{ steps.selector.outputs.select && format('--select {0}', steps.selector.outputs.select) }} \
            --target prod \
            $FULL_REFRESH_FLAG

      - name: Upload manifest
        if: success() && github.event.schedule == '0 4 * * *'
        run: |
          aws s3 cp ./target/manifest.json \
            s3://my-dbt-artifacts/manifest/manifest.json

      - name: Source freshness
        if: success() && github.event.schedule == '0 4 * * *'
        run: dbt source freshness --target prod
```

## Auxiliary workflow: source freshness alerting

```yaml
# .github/workflows/dbt-source-freshness.yml
name: dbt-source-freshness

on:
  schedule:
    - cron: '0 */4 * * *'        # every 4 hours

jobs:
  freshness:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install dbt-core dbt-snowflake
      - run: dbt deps

      - name: Source freshness
        id: freshness
        run: dbt source freshness --target prod || echo "FRESHNESS_FAILED=1" >> $GITHUB_ENV

      - name: Notify on failure
        if: env.FRESHNESS_FAILED == '1'
        run: |
          # POST to Slack/PagerDuty/etc
          curl -X POST "${{ secrets.SLACK_WEBHOOK }}" \
            -H 'Content-Type: application/json' \
            -d '{"text": "dbt source freshness alert in production"}'
```

## profiles.yml for CI

Place at `.ci/profiles.yml`:

```yaml
my_project:
  target: ci
  outputs:
    ci:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: "{{ env_var('SNOWFLAKE_USER') }}"
      password: "{{ env_var('SNOWFLAKE_PASSWORD') }}"
      role: "{{ env_var('SNOWFLAKE_ROLE') }}"
      warehouse: "{{ env_var('SNOWFLAKE_WAREHOUSE') }}"
      database: "{{ env_var('SNOWFLAKE_DATABASE') }}"
      schema: "{{ env_var('DBT_CI_SCHEMA') }}"
      threads: 16
      query_tag: "dbt:ci:pr-{{ env_var('GITHUB_PR_NUMBER', 'unknown') }}"

    prod:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: "{{ env_var('SNOWFLAKE_PROD_USER') }}"
      password: "{{ env_var('SNOWFLAKE_PROD_PASSWORD') }}"
      role: TRANSFORMER_PROD
      warehouse: TRANSFORMING_PROD
      database: ANALYTICS
      schema: ANALYTICS
      threads: 16
      query_tag: "dbt:prod:{{ env_var('GITHUB_RUN_ID', 'manual') }}"
```

## Required GitHub secrets

For Snowflake:

- `SNOWFLAKE_ACCOUNT`
- `SNOWFLAKE_CI_USER` / `SNOWFLAKE_CI_PASSWORD`
- `SNOWFLAKE_PROD_USER` / `SNOWFLAKE_PROD_PASSWORD`

For BigQuery:

- `GCP_PROJECT_CI` / `GCP_PROJECT_PROD`
- `GCP_KEYFILE_JSON_CI` / `GCP_KEYFILE_JSON_PROD`

For Databricks:

- `DATABRICKS_HOST`
- `DATABRICKS_CI_TOKEN` / `DATABRICKS_PROD_TOKEN`
- `DATABRICKS_CI_HTTP_PATH` / `DATABRICKS_PROD_HTTP_PATH`

For S3 manifest storage:

- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

## Common workflow improvements

### Cache `dbt_packages/`

```yaml
- uses: actions/cache@v4
  with:
    path: dbt_packages
    key: dbt-packages-${{ hashFiles('packages.yml') }}
```

Saves a few seconds on every run. Adds up over hundreds of PRs.

### Comment on PR with results

```yaml
- name: Comment on PR
  if: always()
  uses: actions/github-script@v7
  with:
    script: |
      const failed = '${{ job.status }}' !== 'success';
      const body = failed
        ? '❌ dbt CI failed. Check the logs.'
        : '✅ dbt CI passed.';
      github.rest.issues.createComment({
        owner: context.repo.owner,
        repo: context.repo.repo,
        issue_number: context.issue.number,
        body: body
      });
```

### Run sqlfluff in CI

```yaml
- name: Lint
  run: |
    pip install sqlfluff sqlfluff-templater-dbt
    sqlfluff lint models --dialect snowflake
```

## Things to avoid

1. **Hardcoding credentials in workflow YAML.** Always use `secrets.*`.
2. **Sharing the prod target with CI.** A misconfigured PR could write to production. Strict role separation.
3. **No timeout.** A stuck dbt run can consume runner time indefinitely.
4. **No cleanup of CI schemas.** Warehouse fills up; cost balloons.
5. **Running prod jobs from forks.** `pull_request` events from forks don't have access to secrets. Use `pull_request_target` carefully (with reviewer protection) or restrict CI to internal PRs.
