{{ config(materialized='view') }}

with source as (

    select * from {{ source('stripe', 'charges') }}

),

renamed as (

    select
        id                              as charge_id,
        customer                        as customer_id,
        invoice                         as invoice_id,
        balance_transaction             as balance_transaction_id,

        -- amounts: Stripe stores in the smallest currency unit (cents)
        amount / 100.0                  as amount_usd,
        amount_refunded / 100.0         as amount_refunded_usd,
        amount_captured / 100.0         as amount_captured_usd,
        application_fee_amount / 100.0  as application_fee_usd,
        currency                        as currency_code,

        status                          as charge_status,
        captured                        as is_captured,
        refunded                        as is_refunded,
        disputed                        as is_disputed,
        paid                            as is_paid,

        description                     as charge_description,
        statement_descriptor            as statement_descriptor,
        receipt_email                   as receipt_email,

        cast(created as timestamp)      as created_at,
        cast(_loaded_at as timestamp)   as ingested_at

    from source

)

select * from renamed
