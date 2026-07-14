-- models/staging/stg_yellow_taxi.sql
-- ────────────────────────────────────────────────────────────────────────────
-- Staging model: clean, type-cast, and standardise raw taxi trip data.
-- Materialized as a VIEW for lightweight access.
-- ────────────────────────────────────────────────────────────────────────────

{{ config(
    materialized = 'view',
    schema       = 'staging',
    tags         = ['staging', 'taxi']
) }}

with source as (

    select * from {{ source('raw', 'yellow_taxi_trips') }}

),

cleaned as (

    select
        -- ── Vendor ───────────────────────────────────────────────────────
        vendorid::integer                                       as vendor_id,

        -- ── Timestamps ───────────────────────────────────────────────────
        tpep_pickup_datetime::timestamp                         as pickup_datetime,
        tpep_dropoff_datetime::timestamp                        as dropoff_datetime,

        -- ── Trip info ────────────────────────────────────────────────────
        passenger_count::integer                                as passenger_count,
        trip_distance::numeric(10, 2)                           as trip_distance_miles,

        -- ── Location IDs ─────────────────────────────────────────────────
        pulocationid::integer                                   as pickup_location_id,
        dolocationid::integer                                   as dropoff_location_id,

        -- ── Rate & payment ───────────────────────────────────────────────
        ratecodeid::integer                                     as rate_code_id,
        payment_type::integer                                   as payment_type,

        -- ── Fare breakdown ───────────────────────────────────────────────
        fare_amount::numeric(10, 2)                             as fare_amount,
        extra::numeric(10, 2)                                   as extra_charges,
        mta_tax::numeric(10, 2)                                 as mta_tax,
        tip_amount::numeric(10, 2)                              as tip_amount,
        tolls_amount::numeric(10, 2)                            as tolls_amount,
        improvement_surcharge::numeric(10, 2)                   as improvement_surcharge,
        total_amount::numeric(10, 2)                            as total_amount,

        -- ── Pre-computed by ETL ───────────────────────────────────────────
        trip_duration_minutes::numeric(10, 2)                   as trip_duration_minutes,

        -- ── Time dimensions (set by ETL) ──────────────────────────────────
        pickup_date::date                                       as pickup_date,
        pickup_hour::integer                                    as pickup_hour,
        pickup_day_of_week::integer                             as pickup_day_of_week,
        pickup_month::integer                                   as pickup_month,
        time_of_day                                             as time_of_day,

        -- ── Metadata ──────────────────────────────────────────────────────
        current_timestamp                                       as dbt_loaded_at

    from source

    -- Safety net: only include records that passed ETL filters
    where
        trip_duration_minutes between 1 and 360
        and fare_amount      > 0
        and trip_distance    > 0
        and passenger_count between 1 and 6

)

select * from cleaned
