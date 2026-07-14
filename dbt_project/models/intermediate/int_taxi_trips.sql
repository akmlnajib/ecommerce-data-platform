-- models/intermediate/int_taxi_trips.sql
-- ────────────────────────────────────────────────────────────────────────────
-- Intermediate model: enrich staged trips with derived business metrics.
-- Materialized as a TABLE for query performance.
-- ────────────────────────────────────────────────────────────────────────────

{{ config(
    materialized = 'table',
    schema       = 'intermediate',
    tags         = ['intermediate', 'taxi']
) }}

with stg_trips as (

    select * from {{ ref('stg_yellow_taxi') }}

),

enriched as (

    select
        -- ── All staging columns ────────────────────────────────────────────
        *,

        -- ── Speed (mph) ────────────────────────────────────────────────────
        case
            when trip_duration_minutes > 0
            then round((trip_distance_miles / trip_duration_minutes) * 60, 2)
            else null
        end                                                 as avg_speed_mph,

        -- ── Revenue per mile ──────────────────────────────────────────────
        case
            when trip_distance_miles > 0
            then round(total_amount / trip_distance_miles, 2)
            else null
        end                                                 as revenue_per_mile,

        -- ── Tip percentage ─────────────────────────────────────────────────
        case
            when fare_amount > 0
            then round((tip_amount / fare_amount) * 100, 2)
            else 0
        end                                                 as tip_percentage,

        -- ── Payment type label ─────────────────────────────────────────────
        case payment_type
            when 1 then 'Credit Card'
            when 2 then 'Cash'
            when 3 then 'No Charge'
            when 4 then 'Dispute'
            when 5 then 'Unknown'
            when 6 then 'Voided Trip'
            else        'Other'
        end                                                 as payment_type_label,

        -- ── Day of week label ──────────────────────────────────────────────
        case pickup_day_of_week
            when 0 then 'Monday'
            when 1 then 'Tuesday'
            when 2 then 'Wednesday'
            when 3 then 'Thursday'
            when 4 then 'Friday'
            when 5 then 'Saturday'
            when 6 then 'Sunday'
        end                                                 as day_of_week_label,

        -- ── Month label ────────────────────────────────────────────────────
        to_char(pickup_datetime, 'Month')                   as month_label

    from stg_trips

),

filtered as (

    -- Remove physical outliers that survived ETL
    select * from enriched
    where
        (avg_speed_mph    is null or avg_speed_mph    < 100)   -- max ~100 mph in NYC
        and (revenue_per_mile is null or revenue_per_mile < 200)  -- sanity check

)

select * from filtered
