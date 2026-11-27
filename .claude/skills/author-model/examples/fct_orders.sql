{{ config(
    materialized='table',
    cluster_by=['order_date']
) }}

with orders as (

    select * from {{ ref('int_orders__joined_with_items') }}

),

customers as (

    select * from {{ ref('stg_shopify__customers') }}

),

final as (

    select
        -- keys
        o.order_id,
        o.customer_id,

        -- customer attributes (denormalized for BI ergonomics)
        c.customer_email,
        c.customer_country_code,
        c.customer_signup_date,

        -- order attributes
        o.order_status,
        o.is_paid,
        o.gross_revenue_usd,
        o.item_quantity,
        o.item_count,
        o.product_ids,

        -- timestamps
        o.created_at        as order_at,
        o.order_date

    from orders o
    left join customers c on c.customer_id = o.customer_id

)

select * from final
