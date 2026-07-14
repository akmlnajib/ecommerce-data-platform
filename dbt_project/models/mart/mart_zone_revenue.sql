-- models/mart/mart_zone_revenue.sql
-- ────────────────────────────────────────────────────────────────────────────
-- Mart model: revenue and performance metrics aggregated by pickup zone.
-- Used for map/bar charts in Superset.
-- ────────────────────────────────────────────────────────────────────────────

{{ config(
    materialized = 'table',
    schema       = 'mart',
    tags         = ['mart', 'geo']
) }}

with trips as (

    select * from {{ ref('int_taxi_trips') }}

),

zone_agg as (

    select
        pickup_location_id,

        -- ── Volume ─────────────────────────────────────────────────────────
        count(*)                                        as total_trips,
        sum(passenger_count)                            as total_passengers,

        -- ── Revenue ────────────────────────────────────────────────────────
        round(sum(total_amount),    2)                  as total_revenue,
        round(avg(total_amount),    2)                  as avg_revenue_per_trip,
        round(avg(tip_percentage),  2)                  as avg_tip_pct,
        round(sum(tip_amount),      2)                  as total_tips,

        -- ── Trip characteristics ───────────────────────────────────────────
        round(avg(trip_distance_miles),    2)           as avg_distance_miles,
        round(avg(trip_duration_minutes),  2)           as avg_duration_minutes,
        round(avg(avg_speed_mph),          2)           as avg_speed_mph,

        -- ── Peak hour ─────────────────────────────────────────────────────
        mode() within group (order by pickup_hour)      as peak_pickup_hour,

        -- ── Most common payment ────────────────────────────────────────────
        mode() within group (order by payment_type_label) as top_payment_method

    from trips
    group by pickup_location_id

)

select
    *,
    -- Revenue rank (1 = highest earning zone)
    rank() over (order by total_revenue desc)           as revenue_rank,
    -- Trip volume rank
    rank() over (order by total_trips desc)             as trip_volume_rank
from zone_agg
order by total_revenue desc
