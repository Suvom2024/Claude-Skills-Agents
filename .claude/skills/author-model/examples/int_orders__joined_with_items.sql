{{ config(materialized='ephemeral') }}

with orders as (

    select * from {{ ref('stg_shopify__orders') }}

),

order_items as (

    select * from {{ ref('stg_shopify__order_items') }}

),

items_per_order as (

    select
        order_id,
        sum(quantity * unit_price_usd)  as gross_revenue_usd,
        sum(quantity)                   as item_quantity,
        count(order_item_id)            as item_count,
        listagg(distinct product_id, ', ') within group (order by product_id)
                                        as product_ids
    from order_items
    group by 1

),

joined as (

    select
        o.order_id,
        o.customer_id,
        o.order_status,
        o.is_paid,
        o.created_at,
        date_trunc('day', o.created_at) as order_date,

        coalesce(i.gross_revenue_usd, 0) as gross_revenue_usd,
        coalesce(i.item_quantity, 0)     as item_quantity,
        coalesce(i.item_count, 0)        as item_count,
        i.product_ids

    from orders o
    left join items_per_order i on i.order_id = o.order_id

)

select * from joined
