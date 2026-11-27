# Naming Conventions

A naming convention is a forcing function. With consistent names, a new engineer can find what they need in five minutes; without, every project is a treasure hunt. Adopt these conventions, document them in the project README, and lint them in CI with `dbt-project-evaluator`.

## Models

| Layer | Pattern | Example |
|---|---|---|
| Staging | `stg_<source>__<entity>` | `stg_stripe__charges` |
| Intermediate | `int_<entity>__<verb>` | `int_orders__joined_with_items` |
| Fact | `fct_<entity>` | `fct_orders` |
| Dimension | `dim_<entity>` | `dim_customers` |
| Aggregate / accumulator | `agg_<entity>__<grain>` | `agg_orders__daily` |
| Bridge / mapping | `br_<entity_a>__<entity_b>` | `br_customers__products` |

Notes:

- **Double underscore** separates semantic units (source from entity, entity from verb). It makes parsing names easier (split on `__`, not `_`).
- **Singular vs plural** — pick one and stick with it. Most teams go singular for entities (`stg_stripe__charge`) but plural is also defensible. Be consistent.
- **No abbreviations** in model names unless they're universally understood (`fct`, `dim`, `agg`, `int`, `stg`). Spell out everything else: `customer_lifetime_value`, not `cust_ltv`.
- **No environment prefixes** in model names. Environment is a schema concern.

## Columns

### IDs

- `<entity>_id` for the entity's natural identifier: `customer_id`, `order_id`, `product_id`.
- `<entity>_pk` for surrogate primary keys: `order_line_pk` (when generated via `generate_surrogate_key`).
- For composite natural keys, expose them as `<entity>_id` and `<sub_entity>_id`, plus a derived surrogate `<entity>_pk`.

### Timestamps and dates

- `..._at` for timestamps with time of day: `created_at`, `updated_at`, `delivered_at`.
- `..._date` for date-truncated values: `order_date`, `signup_date`. Always store as `date` type, not `string`.
- For "did event happen by date X" booleans: `is_<event>_by_<date>`.

### Booleans

- `is_<adjective>` or `has_<noun>` — `is_active`, `has_subscription`, `is_paid`.
- Always store as boolean type if the warehouse supports it. Avoid `1/0` integer encodings except in legacy fact-table patterns where the column is summed.
- Never use `flag_` as a prefix; `is_` and `has_` read better.

### Currencies and units

- Always include the unit: `amount_usd`, `weight_kg`, `duration_seconds`. Prevents silent unit confusion.
- Prefer base units in the warehouse (cents, milliseconds) only if the source uses them and the conversion is well-documented.
- For multi-currency: `amount_native`, `amount_usd`, `currency_code`. Don't try to pre-convert everything to USD — keep the original.

### Counts

- `<noun>_count` for counts: `order_count`, `item_count`, `error_count`.
- Don't prefix with `num_` or `count_`.

### Enumerations

- Singular noun: `status`, `tier`, `type`. Not `statuses`.
- Document the value list with `accepted_values` test and a doc block.

## Schemas

| Environment | Schema pattern |
|---|---|
| Production | `staging`, `intermediate`, `marts` (and per-area sub-schemas: `marts_finance`) |
| Per-PR CI | `dbt_pr_<number>` |
| Per-developer dev | `dbt_<username>` |

For more granularity in production, use `<layer>_<area>`: `marts_finance`, `marts_product`. Don't collapse all marts into one schema; downstream consumers benefit from the separation.

## Sources

- Source name = source system: `stripe`, `shopify`, `salesforce`, `segment`. Not `prod_stripe` or `raw_stripe` — environment and "rawness" are separate concerns.
- Table name = upstream table name, exactly. Don't rename in the source declaration.
- Source YAML files: `_<source>__sources.yml`. Leading underscore sorts to top.

## Tests

- Generic tests: built-in or `<adjective>_<noun>` format: `positive_value`, `valid_email`, `non_overlapping_periods`.
- Singular tests: `assert_<invariant>.sql`: `assert_revenue_matches_orders.sql`, `assert_no_orphan_subscriptions.sql`. The `assert_` prefix makes the test directory scannable.

## Macros

- Verb-first: `clean_email`, `parse_user_agent`, `build_audit_columns`.
- Cross-adapter dispatched macros: `<verb>_<noun>` plus `<adapter>__<verb>_<noun>` implementations.
- Custom generic tests: `<adjective>_<noun>` to match the test name they generate.

## YAML files

- Models: `_<area>__models.yml`. One per directory.
- Sources: `_<source>__sources.yml`. One per source system.
- Exposures: `_<area>__exposures.yml`. One per area.
- Doc blocks: `_<area>__docs.md`. One per area.

The leading underscore is a convention, not a syntax requirement, but it makes file listings dramatically more readable.

## Things to avoid

- **Source-system prefixes on marts**: `fct_stripe_revenue` is wrong. The mart blends sources; the consumer doesn't care which source it came from.
- **Inconsistent casing**: `Order_Id` vs `order_id`. Pick lowercase snake_case and stay there.
- **Reserved words as column names**: `order`, `desc`, `from`, `select`. Causes quoting headaches across adapters.
- **Numeric prefixes**: `1_orders.sql`. Use a layer prefix or directory structure instead.
- **Special characters**: spaces, hyphens, periods. Stick to letters, numbers, and underscores.

## Enforcing conventions

`dbt-project-evaluator` is the right tool. It catches:

- Models in the wrong layer (a `stg_` doing joins, an `int_` exposed downstream).
- Models without the right prefix.
- Tests on the wrong layer.
- Sources joined directly to marts.

Run it weekly as part of CI. A failing run is a maintenance debt to address.
