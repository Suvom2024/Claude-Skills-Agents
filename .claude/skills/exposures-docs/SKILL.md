---
name: exposures-docs
description: >
  Document downstream consumers with exposures, write doc blocks, generate the dbt docs site, and keep model
  metadata clean. Use when the user asks to "add an exposure", "document this model", "write a doc block",
  "generate dbt docs", "track which dashboards depend on this model", or wants to make the lineage graph
  reflect downstream usage.
metadata:
  version: "0.1.0"
---

# Exposures and Documentation

dbt's docs are only useful if they exist and stay current. Exposures extend the lineage graph beyond the warehouse to the BI dashboards, applications, and ML jobs that consume the data. Together they answer "if I change this model, what breaks?" — without it, every refactor is a guess.

## Exposures

An exposure is a YAML declaration of something downstream of dbt that depends on specific models. It does not generate SQL. Its only job is to extend the DAG and documentation.

```yaml
# models/marts/sales/_sales__exposures.yml
version: 2

exposures:
  - name: weekly_revenue_dashboard
    label: "Weekly Revenue Dashboard"
    type: dashboard
    maturity: high
    url: https://bi.example.com/dashboards/123
    description: |
      Executive-level weekly revenue dashboard. Reviewed in Monday EBR.

    depends_on:
      - ref('fct_orders')
      - ref('dim_customers')
      - metric('gross_revenue')

    owner:
      name: Analytics Team
      email: analytics@example.com
```

### Why every project should use them

1. **Impact analysis.** `dbt ls --select +fct_orders` lists all upstreams; with exposures, `dbt ls --select fct_orders+` shows downstream BI dashboards too.
2. **Test scoping.** `dbt test --select +exposure:weekly_revenue_dashboard` runs only the tests behind a specific consumer — useful before a release.
3. **Ownership.** Exposures carry an owner, so when a model breaks you know who to notify.
4. **Documentation.** The dbt docs site renders exposures as nodes in the lineage graph.

### Exposure types

| Type | Use for |
|---|---|
| `dashboard` | BI dashboards (Tableau, Looker, Mode, Hex, Sigma, Lightdash) |
| `notebook` | Recurring notebooks (production data science, ML scoring) |
| `analysis` | One-off analyses worth tracking |
| `ml` | Model training pipelines that consume marts |
| `application` | Production apps reading marts (reverse ETL, embedded analytics) |

### Maturity levels

- `high` — production, owned, stable. Breaking it triggers an incident.
- `medium` — production, but evolving.
- `low` — experimental, prototype. Don't optimize for it.

Maturity changes how aggressively you should communicate breaking changes.

## Doc blocks

Doc blocks are reusable Markdown snippets you can attach to any documented entity (model, column, source, exposure):

```markdown
{# models/marts/sales/_sales__docs.md #}

{% docs order_status %}
The lifecycle status of an order.

| Value | Meaning |
|---|---|
| `pending` | Submitted, not yet paid. |
| `paid` | Payment confirmed, awaiting fulfillment. |
| `shipped` | In transit. |
| `delivered` | Confirmed delivered. |
| `returned` | Customer initiated return; partial or full refund issued. |
| `cancelled` | Cancelled before fulfillment. |
{% enddocs %}
```

Reference it from YAML:

```yaml
- name: status
  description: "{{ doc('order_status') }}"
```

Use doc blocks any time the same description applies to the same column in multiple models.

## Description conventions

A good description answers four questions:

1. **What is this?** "One row per completed order, with line items aggregated to order grain."
2. **Where does it come from?** "Built from `int_orders__joined_with_items` and `stg_shopify__customers`."
3. **What's the grain?** "One row per `order_id`. Includes only orders with `status = 'completed'`."
4. **Who owns it?** Set in `meta:` or in the model file's frontmatter.

Apply this rule:

- Every model has a description.
- Every column on every mart-layer model has a description.
- Every column with non-obvious semantics on staging models has a description.

## Meta fields

`meta:` lets you attach arbitrary key-value pairs to any documented entity:

```yaml
- name: fct_orders
  meta:
    owner: analytics-team
    pii: false
    sla: P1
    refresh_cadence: hourly
    last_reviewed: 2026-04-01
```

Useful for:

- **Ownership** — drives notifications and on-call rotation.
- **Data classification** — `pii: true` or `sensitivity: restricted`. Doubles as input to access policies.
- **SLAs** — what's the consequence of this being broken?
- **Audit metadata** — last review date, contract version.

`meta:` is yours to design. Settle on a small schema your team uses everywhere; consistency is the value.

## dbt docs

```bash
dbt docs generate    # build the manifest and catalog
dbt docs serve       # serve at localhost:8080
```

The docs site renders the full DAG, every model with its description and tests, and (with a recent enough dbt version) exposures and metrics.

For production, host the generated site somewhere durable: an S3 bucket with CloudFront, GitHub Pages, or a managed BI tool's data catalog. Don't rely on `dbt docs serve` running on someone's laptop.

## Persisted docs

Set `+persist_docs` in `dbt_project.yml` so column descriptions are written to the warehouse:

```yaml
models:
  my_project:
    +persist_docs:
      relation: true
      columns: true
```

BI tools that read column metadata directly from the warehouse (Looker via `column_descriptions`, Tableau, Snowflake's data catalog) will pick this up. One YAML, two places it shows up — high leverage.

## Scaling docs maintenance

Docs rot fast. Forcing functions that help:

1. **Pre-commit hook**: fail commits that introduce a model without a description. Use `dbt-project-evaluator` or a custom pre-commit check.
2. **CI gate**: fail the PR if any *new* mart-layer column lacks a description.
3. **Periodic audit**: run `dbt-project-evaluator` weekly; surface the report to the team.
4. **Required PR template field**: "What's the exposure or downstream consumer of this change?" — this nudges authors to update or create exposures.

## Common mistakes

1. **Describing the column with its name.** "`customer_id`: the customer ID." Useless. Either say something meaningful or omit.
2. **Missing exposures for production consumers.** Without them, refactors are blind. Add an exposure the day a dashboard goes to production.
3. **Doc blocks for one-off content.** If the description is used once, put it in YAML directly. Doc blocks earn their cost when reused.
4. **`meta:` schema sprawl.** Three teams set three different keys for ownership. Pick one (`meta.owner`), document it, enforce it.
5. **Letting `description: ""` ship.** `dbt-project-evaluator` flags these. Treat them as compile errors.

## Additional resources

- `references/exposures.md` — exposure patterns by consumer type (dashboards, ML, reverse ETL, embedded apps).
- `references/doc-blocks.md` — doc-block authoring patterns and a starter library.
- `references/persist-docs.md` — adapter-specific behavior of `+persist_docs` and BI tool integrations.
