---
name: init-project
description: >
  Scaffold a new dbt project with a layered folder structure, dbt_project.yml, profiles, and adapter-specific configuration.
  Use when the user asks to "set up a new dbt project", "scaffold a dbt repo", "initialize dbt", "create a dbt project from scratch",
  "bootstrap an analytics project", or wants opinionated defaults for a fresh dbt installation on Snowflake, BigQuery, Databricks,
  or Postgres/Redshift.
metadata:
  version: "0.1.0"
---

# Initialize a dbt Project

Scaffold a new dbt project with a layered, production-ready folder structure that scales from one model to thousands.

## Steps

1. Confirm the target adapter (Snowflake, BigQuery, Databricks, Postgres, Redshift). If not stated, ask. The adapter changes the profile, dependencies, and a few `dbt_project.yml` defaults.
2. Confirm the project name. Use `snake_case`, lowercase, no spaces. This is the value of `name` in `dbt_project.yml` and the top-level package namespace.
3. Confirm the source layout: how many sources, what they are called, and whether the user already has raw data landed. If unknown, scaffold one example source.
4. Create the directory structure (see "Standard layout" below) using shell commands or file writes.
5. Generate the four core files: `dbt_project.yml`, `profiles.yml` (in `~/.dbt/` or in-repo for CI), `packages.yml`, `.gitignore`.
6. Generate one example staging model, one example source YAML, and one example mart so the user can run `dbt build` immediately and see a green pipeline.
7. Print install commands and a one-line "first run" command tailored to the adapter.

## Standard layout

```
my_project/
├── dbt_project.yml
├── packages.yml
├── profiles.yml                      # only if running in CI; usually lives in ~/.dbt/
├── .gitignore
├── README.md
├── analyses/
├── macros/
├── models/
│   ├── staging/                      # 1:1 with source tables, light renaming/casting only
│   │   └── <source_system>/
│   │       ├── _<source_system>__sources.yml
│   │       ├── _<source_system>__models.yml
│   │       └── stg_<source_system>__<entity>.sql
│   ├── intermediate/                 # purpose-built building blocks, not exposed to BI
│   │   └── <business_area>/
│   │       └── int_<entity>__<verb>.sql
│   └── marts/                        # one folder per business area; the contract surface
│       └── <business_area>/
│           ├── _<business_area>__models.yml
│           ├── fct_<entity>.sql
│           └── dim_<entity>.sql
├── seeds/
├── snapshots/
└── tests/                            # singular tests
```

This three-layer pattern (staging → intermediate → marts) is the dbt Labs project-structure recommendation and the most widely adopted convention. It keeps responsibilities narrow at each layer and makes refactoring local.

## dbt_project.yml — opinionated defaults

```yaml
name: 'my_project'
version: '1.0.0'
profile: 'my_project'

model-paths: ["models"]
analysis-paths: ["analyses"]
test-paths: ["tests"]
seed-paths: ["seeds"]
macro-paths: ["macros"]
snapshot-paths: ["snapshots"]

clean-targets:
  - "target"
  - "dbt_packages"

models:
  my_project:
    +persist_docs:
      relation: true
      columns: true
    staging:
      +materialized: view
      +schema: staging
    intermediate:
      +materialized: ephemeral
      +schema: intermediate
    marts:
      +materialized: table
      +schema: marts

vars:
  # Shared variables. Prefer environment-driven values for anything secret or environment-specific.
  start_date: '2020-01-01'
```

Notes on these defaults:

- Staging is `view` because the data is small and freshly landed; cost of materialization rarely pays off.
- Intermediate is `ephemeral` so it doesn't pollute the warehouse with dozens of helper tables. Switch to `view` or `table` later if compile time blows up or you want to inspect them.
- Marts are `table` because they are the BI/consumer contract; query latency matters, and full refresh is usually cheap at this layer. Convert to `incremental` when row counts justify it (see the `incremental` skill).
- `+persist_docs` writes column descriptions back to the warehouse so BI tools see them.

## packages.yml — recommended starter set

```yaml
packages:
  - package: dbt-labs/dbt_utils
    version: [">=1.1.0", "<2.0.0"]
  - package: calogica/dbt_expectations
    version: [">=0.10.0", "<0.11.0"]
  - package: dbt-labs/codegen
    version: [">=0.12.0", "<0.13.0"]
```

`dbt_utils` covers cross-database SQL helpers, `dbt_expectations` adds Great-Expectations-style tests, `codegen` generates source and base-model boilerplate. See `references/packages.md` for guidance on choosing additional packages.

## profiles.yml

`profiles.yml` belongs in `~/.dbt/profiles.yml` for local development and is supplied via environment variables in CI. Adapter-specific templates are in:

- `references/snowflake.md`
- `references/bigquery.md`
- `references/databricks.md`
- `references/postgres-redshift.md`

Every template uses environment variables for credentials. **Never** commit credentials to the project directory.

## Naming conventions

- Models: `stg_<source>__<entity>`, `int_<entity>__<verb>`, `fct_<entity>`, `dim_<entity>`. Double underscores separate semantic units.
- Source files: `_<source>__sources.yml`, `_<source>__models.yml`. The leading underscore keeps them at the top of file listings.
- Schemas: `staging`, `intermediate`, `marts`, plus environment prefixes if you use them (`dev_marts`, `prod_marts`).

The full naming guide lives in `references/naming-conventions.md`.

## .gitignore essentials

```
target/
dbt_packages/
logs/
.user.yml
profiles.yml
```

## First run

After scaffolding, the user should be able to:

```bash
dbt deps                  # install packages
dbt seed                  # load any CSV seeds
dbt run                   # build all models
dbt test                  # run all data tests
dbt build                 # the above three combined, with selectors and ordering
```

If `dbt build` succeeds end-to-end with the example model, the scaffold is correct.

## Additional resources

- `references/dbt-project-yml.md` — full annotated `dbt_project.yml` reference.
- `references/profiles.md` — profile authoring patterns including target switching, threads tuning, role separation.
- `references/naming-conventions.md` — naming rules across models, columns, schemas, sources, exposures, tests.
- `references/packages.md` — the dbt package ecosystem, what to install when, and how to evaluate new packages.
- `references/snowflake.md`, `references/bigquery.md`, `references/databricks.md`, `references/postgres-redshift.md` — adapter-specific configuration and gotchas.
- `examples/` — a complete minimal project the user can copy.
