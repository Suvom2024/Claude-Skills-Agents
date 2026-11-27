# BigQuery Profile and Project Setup

## Install the adapter

```bash
pip install dbt-bigquery
```

## profiles.yml template

```yaml
my_project:
  target: dev
  outputs:
    dev:
      type: bigquery
      method: oauth                       # browser-based for local dev
      project: "{{ env_var('GCP_PROJECT', 'analytics-dev') }}"
      dataset: "{{ env_var('DBT_DATASET', 'dbt_dev') }}"
      threads: 8
      timeout_seconds: 300
      location: US
      priority: interactive
      retries: 1

    ci:
      type: bigquery
      method: service-account-json
      project: "{{ env_var('GCP_PROJECT_CI') }}"
      dataset: "{{ env_var('DBT_CI_DATASET') }}"
      keyfile_json: "{{ env_var('GCP_KEYFILE_JSON') | as_native }}"
      threads: 16
      location: US
      priority: batch

    prod:
      type: bigquery
      method: service-account-json
      project: "{{ env_var('GCP_PROJECT_PROD') }}"
      dataset: analytics
      keyfile_json: "{{ env_var('GCP_KEYFILE_JSON_PROD') | as_native }}"
      threads: 16
      location: US
      priority: interactive
```

## Authentication methods

| Method | Use for |
|---|---|
| `oauth` | Local dev. Pops a browser the first time. |
| `oauth-secrets` | Local dev when browser flow is blocked. |
| `service-account-json` | CI / production. Inline JSON via env var. |
| `service-account` | CI / production. File path on disk. |

For service accounts, prefer Workload Identity Federation in GCP-native runners — no long-lived keys.

## Project, dataset, and IAM design

| Environment | Project | Dataset | Service account |
|---|---|---|---|
| dev | `analytics-dev` | `dbt_<user>` | n/a (oauth) |
| ci | `analytics-ci` | `dbt_pr_<number>` | `dbt-ci@analytics-ci.iam` |
| prod | `analytics-prod` | `analytics`, `staging`, `intermediate`, `marts` | `dbt-prod@analytics-prod.iam` |

Required IAM roles for the dbt service account:

- `roles/bigquery.dataEditor` on the target dataset(s).
- `roles/bigquery.dataViewer` on the source dataset(s).
- `roles/bigquery.jobUser` on the project (to run jobs).
- `roles/bigquery.metadataViewer` on the source project (to introspect schemas).

Avoid `roles/bigquery.admin` outside one-off setup work.

## Locations

BigQuery datasets are region-bound. Source dataset and target dataset must be in compatible locations:

- Same region (`us-central1`, `europe-west1`) → fastest, cheapest.
- Same multi-region (`US`, `EU`) → works.
- Cross-region → either copy to the target region first, or use external queries (slower, more expensive).

Pick the location once and stick with it. Migrating later is a project.

## Pricing model

Choose between **on-demand** (per-byte-scanned) and **flat-rate slots** (fixed slot reservation, billed hourly). Most production dbt projects come out ahead with reserved slots once they're at scale; on-demand is fine for small projects and dev.

Set in the warehouse, not in dbt — but note in the profile which model the project uses, since slot exhaustion looks different from byte-cost overruns.

## dbt_project.yml additions for BigQuery

```yaml
models:
  my_project:
    +partition_by:
      field: event_date
      data_type: date
      granularity: day
    +cluster_by: ['user_id']
    +require_partition_filter: true       # forces partition predicate; saves cost
```

`require_partition_filter` is one of the highest-leverage settings — it prevents accidental full-table scans by failing queries that don't include a partition predicate.

## Slot priority

`priority: interactive` for prod (latency-sensitive). `priority: batch` for CI (queues if slots are full, doesn't fail). Set per-target, not per-model.

## Common setup errors

- **`Access Denied: BigQuery BigQuery: Permission bigquery.jobs.create denied`** — service account lacks `roles/bigquery.jobUser`.
- **`Cannot query over table without a filter over partition column`** — `require_partition_filter: true` is set and the query doesn't include the partition column. Add a filter or unset.
- **`Could not deserialize key data`** — `keyfile_json` env var has escaped or malformed JSON. Use `as_native` or load from file.
- **Cross-region failures on `ref()`** — source dataset is in a different region than target. Copy or move.
