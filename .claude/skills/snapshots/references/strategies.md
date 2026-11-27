# Snapshot Strategies: Timestamp vs Check

The choice of strategy is the single biggest decision in snapshot design. Pick wrong and you'll either miss changes or rebuild history every run. This reference walks through both strategies in depth.

## Timestamp strategy

dbt detects changes by comparing the source's `updated_at` to the snapshot's last-seen `updated_at` for that key. When the source value is newer, dbt records a new version.

### Requirements

The source must have a column that:

1. Increases monotonically when the row changes.
2. Is updated *every time* the row changes — including small updates.
3. Has higher granularity than the change cadence (millisecond timestamps for sources that change multiple times per second).

If the source has `updated_at` that's only refreshed nightly, you'll miss intra-day changes.

### Configuration

```sql
{% snapshot orders_snapshot %}
{{
    config(
      target_schema='snapshots',
      unique_key='order_id',
      strategy='timestamp',
      updated_at='updated_at'
    )
}}
select * from {{ source('shopify', 'orders') }}
{% endsnapshot %}
```

### Trade-offs

Pros:

- **Cheap** — comparison is a simple `>`.
- **Robust** — works for wide tables.
- **Predictable** — change detection is unambiguous.

Cons:

- **Requires `updated_at`** — many sources don't have one.
- **Trusts the source** — if the source updates a row without bumping `updated_at`, the snapshot misses the change.
- **Doesn't detect deletes** without `invalidate_hard_deletes`.

## Check strategy

dbt hashes the watched columns and compares to the previously-stored hash. When the hash differs, a new version is recorded.

### Requirements

You must enumerate the columns to watch. Choose carefully:

- Include columns whose changes you actually care about.
- Exclude volatile columns (`last_synced_at`, `etl_run_id`) that change every run without representing a meaningful business event.

### Configuration

```sql
{% snapshot customers_snapshot %}
{{
    config(
      target_schema='snapshots',
      unique_key='customer_id',
      strategy='check',
      check_cols=['email', 'plan_tier', 'shipping_country']
    )
}}
select * from {{ source('crm', 'customers') }}
{% endsnapshot %}
```

`check_cols='all'` watches every column. Use only when you genuinely want every change tracked — and accept that volatile columns will create churn.

### Trade-offs

Pros:

- **Works without `updated_at`**.
- **Detects every change** to the watched columns.
- **Granular control** over what counts as a change.

Cons:

- **More expensive** — full row-by-row hash comparison.
- **Slower than timestamp** on large sources.
- **Requires manual maintenance** of `check_cols` when columns are added.

## Comparison

| Aspect | Timestamp | Check |
|---|---|---|
| Setup effort | Low — one column | Medium — enumerate columns |
| Maintenance | Low | Higher (column list drifts) |
| Performance | Fast | Slower |
| Sensitivity | Misses if `updated_at` not bumped | Catches all column-level changes |
| Volatile columns | Tolerates them | Sensitive — must exclude |
| Ideal source | Transactional data with reliable `updated_at` | CRM-style data without timestamps |

## Hybrid pattern

When the source has an `updated_at` but you don't fully trust it (some operations bypass it), use timestamp as the primary trigger and a singular test to verify completeness:

```sql
-- tests/assert_snapshot_captures_all_changes.sql
with source_versions as (
    select customer_id, count(*) as source_versions
    from {{ source('crm', 'customers_history') }}
    group by 1
),
snapshot_versions as (
    select customer_id, count(*) as snapshot_versions
    from {{ ref('customers_snapshot') }}
    group by 1
)
select s.customer_id
from source_versions s
left join snapshot_versions n using (customer_id)
where s.source_versions > coalesce(n.snapshot_versions, 0)
```

If the source has its own history table, this catches divergence.

## Hard deletes

By default, when a row disappears from the source, the snapshot keeps the last seen version forever. Set `invalidate_hard_deletes=true` to detect deletions:

```sql
{{
    config(
      strategy='timestamp',
      updated_at='updated_at',
      invalidate_hard_deletes=true
    )
}}
```

Now, when a row is missing from the source, dbt sets `dbt_valid_to` on the snapshot's current row, marking it as deleted.

Use this when:

- The source genuinely deletes rows (rare).
- You want to track "this entity no longer exists" as a state.

Don't use this when:

- The source filters rows (e.g., a view that excludes inactive customers). False-positive deletes will record every filtered customer as deleted.
- The source has transient gaps (replication lag, partial loads).

## Performance benchmarks

Rough numbers on a 10M-row source updated daily:

| Strategy | Wall-clock per run | Snowflake credits |
|---|---|---|
| Timestamp | 30–60s | 0.005 |
| Check (5 columns) | 90–180s | 0.015 |
| Check (all columns) | 5–15 min | 0.100+ |

These are illustrative — actual performance depends heavily on the source size, the warehouse, and how many rows actually changed. Measure on your data.

## Backfilling history

Snapshots only capture changes from the moment they start running. They can't reconstruct history that happened before the first `dbt snapshot`.

If the source has its own history table (CDC stream, audit log), you can seed the snapshot:

1. Create the snapshot table with the right shape.
2. Insert backfilled rows manually with appropriate `dbt_valid_from` / `dbt_valid_to` values.
3. Let dbt take over from the next run forward.

This is invasive and error-prone. Better: snapshot from day one, even if you're not yet using the data.

## Resetting a snapshot

Resetting (`drop snapshots.orders_snapshot; dbt snapshot`) is **destructive** — you lose history irrecoverably.

If you must:

1. Clone the existing snapshot first (Snowflake `create table ... clone`, BigQuery `create table ... as select`, etc.). Now you have a recoverable backup.
2. Drop the snapshot.
3. Run `dbt snapshot`. The new history starts fresh.
4. If something went wrong, you have the clone.

Treat snapshot tables as a permanent record. Schema changes to snapshots should be additive only (`alter table add column`), never destructive.

## When not to snapshot

Snapshots are not free. Skip them when:

- The source is already a CDC stream or has its own history table — those have stronger guarantees.
- The source is event-style (immutable). The events themselves are history.
- The mutation cadence is once a year. Manual review is cheaper than snapshot infrastructure.
- You'd snapshot 100 tables. The maintenance cost is real. Snapshot the dimensions that matter to the business; let the rest stay current-only.
