# Snapshot Gotchas

Snapshots are powerful and unforgiving. The mistakes are predictable and the consequences are usually irreversible (because the data being captured is irreversibly mutable in the source). This reference catalogs the failure modes.

## Schema drift breaks snapshots silently

When a column is added to the source, dbt adds it to the snapshot — but with NULL values for all historical rows. That's expected.

When a column is removed from the source, dbt does **not** remove it from the snapshot, but new rows have NULL for that column. Historical context is preserved; new captures lose it.

When a column type changes (string → int), the snapshot fails on the next run.

**Mitigation**: pin source schema with strict tests. Set `accepted_values` and `dbt_expectations.expect_column_values_to_be_in_type_list` on critical source columns. Catch schema drift at the source level before it cascades.

## Late-arriving updates miss the snapshot window

If the source updates a row and bumps `updated_at` to a time *before* the previous snapshot run captured it, the timestamp strategy will miss the change.

Concrete scenario:

1. Tuesday 10am — snapshot runs, sees `updated_at = 09:50`.
2. Tuesday 11am — source backfills a record with `updated_at = 09:30` (earlier than what the snapshot last saw).
3. Wednesday 10am — snapshot runs. The `updated_at = 09:30` is older than the snapshot's last value — no change detected.

**Mitigation**: use the `check` strategy for sources where `updated_at` isn't monotonic, or add a singular test that compares a source-side history table (if it exists) to the snapshot.

## `check_cols='all'` is dangerous

Using `check_cols='all'` watches every column for changes. Consequences:

- Every run that touches an ETL-generated column (`_loaded_at`, `_etl_id`) triggers a new snapshot version, even when the business data didn't change.
- Snapshot table size grows much faster than the rate of meaningful change.
- Storage and query costs balloon.

**Mitigation**: enumerate `check_cols` explicitly. Include only columns whose changes you want to track.

## `unique_key` not unique

The same disaster as incremental models. If the `unique_key` has duplicates in the source:

- The snapshot logic produces non-deterministic results.
- Different runs may pick different versions to preserve.

**Mitigation**: always add a `unique` test on `dbt_scd_id` of the snapshot AND a `unique` test on the source's natural key (in the staging or source layer).

## Hard deletes mistaken for transient gaps

`invalidate_hard_deletes=true` marks rows as deleted when they disappear from the source. If the source has transient gaps (replication lag, filtered queries, partial loads), false-positive deletes accumulate.

Concrete scenario: a Fivetran replication delays for one snapshot run; 10,000 active customers appear "deleted"; next run, they're "undeleted". The snapshot table now has 20,000 spurious version rows.

**Mitigation**: use `invalidate_hard_deletes=true` only when the source is reliably complete on every load. For replicated sources, either skip hard-delete invalidation or build the deletion detection at the staging layer with explicit business logic.

## Dropping and recreating loses history

```sql
-- BAD
drop table snapshots.orders_snapshot;
-- now run dbt snapshot
```

This deletes irrecoverable historical versions. The new snapshot starts fresh and can't reconstruct the past.

**Mitigation**: never drop snapshots casually. If you must rebuild:

1. Clone the existing snapshot table first (warehouse-native zero-copy clone, if available).
2. Drop the snapshot.
3. Run `dbt snapshot`.
4. If the new snapshot is wrong, you have the clone for recovery.

## Forgetting `dbt snapshot` in the schedule

`dbt run` does not run snapshots. `dbt build` does (and runs them in DAG order). If your scheduler runs `dbt run` and `dbt test` separately, snapshots silently never execute.

**Mitigation**: use `dbt build` for orchestration, or add a separate `dbt snapshot` step.

## Snapshot referencing a transformed model

```sql
-- BAD
{% snapshot orders_snapshot %}
{{ config(strategy='timestamp', unique_key='order_id', updated_at='updated_at') }}
select * from {{ ref('stg_shopify__orders') }}    -- references a model
{% endsnapshot %}
```

Best practice is to snapshot directly from `source()`, not from a model. The reason: if the staging model's logic changes, historical snapshot rows would be inconsistent with current ones.

**Mitigation**: snapshot the raw source. Build staging on top of the snapshot if you need history-aware staging.

```sql
-- BETTER
{% snapshot shopify__orders_snapshot %}
{{ config(strategy='timestamp', unique_key='order_id', updated_at='updated_at') }}
select * from {{ source('shopify', 'orders') }}
{% endsnapshot %}
```

## Snapshot of an incremental source

If the source is itself a dbt incremental model, `dbt build` orders things correctly — but if the incremental had a bug that produced wrong historical rows, the snapshot captures the wrong rows.

**Mitigation**: snapshot raw sources, not derived models. If you must snapshot a derived table, treat it as load-bearing and test it heavily.

## Long lookback windows on the source query

Filtering the snapshot's source query to "recent" data:

```sql
-- BAD
select * from {{ source('shopify', 'orders') }}
where created_at >= dateadd('day', -7, current_date)
```

This means the snapshot can't see older rows. If they update, the change is missed.

**Mitigation**: snapshot the full source. If volume is the concern, partition the snapshot table after build (warehouse-side), don't filter at the snapshot level.

## Snapshot table growing unbounded

For high-mutation sources, snapshot tables grow rapidly: every change adds a row.

After 2 years, an hourly snapshot of a 100K-row table can have 100M rows — most of which are old versions nobody queries.

**Mitigation**:

- Cluster/partition the snapshot table by `dbt_valid_from`.
- Periodically archive old versions to cheaper storage (Snowflake Time Travel + zero-copy clone, BigQuery long-term storage tier).
- Reconsider whether you need fine-grained history at all — a daily snapshot may be enough for most use cases.

## Querying snapshots wrong

Common mistake: filtering on the snapshot table without `dbt_valid_to`:

```sql
-- BAD: returns every version of every row
select * from snapshots.orders_snapshot where customer_id = 123
```

```sql
-- GOOD: current state
select * from snapshots.orders_snapshot
where customer_id = 123
  and dbt_valid_to is null
```

```sql
-- GOOD: as-of a specific date
select * from snapshots.orders_snapshot
where customer_id = 123
  and '2024-06-15' >= dbt_valid_from
  and ('2024-06-15' < dbt_valid_to or dbt_valid_to is null)
```

**Mitigation**: build a current-state view on top of the snapshot for BI use. Document the snapshot table as "history; do not query directly."

## Schema column added in the middle of a snapshot's history

When a new column appears, all historical rows have NULL for it. If a downstream consumer expects the column to be populated, it will see NULLs for any pre-column rows.

**Mitigation**: backfill the column where logically possible (constants, derivable values). Document NULL semantics. Add a test asserting the column is non-null for rows after the column-add date.
