-- models/mart/mart_hourly_pattern.sql
-- ────────────────────────────────────────────────────────────────────────────
-- Mart model: trip patterns broken down by hour of day and day of week.
-- Used for heatmap and time-pattern charts in Superset.
-- ────────────────────────────────────────────────────────────────────────────

{{ config(
    materialized = 'table',
    schema       = 'mart',
    tags         = ['mart', 'time-series']
) }}

with trips as (

    select * from {{ ref('int_taxi_trips') }}

),

hourly_agg as (

    select
        pickup_hour,
        pickup_day_of_week,
        day_of_week_label,
        time_of_day,

        -- ── Volume ─────────────────────────────────────────────────────────
        count(*)                                        as total_trips,
        sum(passenger_count)                            as total_passengers,

        -- ── Revenue ────────────────────────────────────────────────────────
        round(sum(total_amount),    2)                  as total_revenue,
        round(avg(total_amount),    2)                  as avg_fare,
        round(avg(tip_percentage),  2)                  as avg_tip_pct,

        -- ── Trip characteristics ───────────────────────────────────────────
        round(avg(trip_duration_minutes), 2)            as avg_duration_minutes,
        round(avg(trip_distance_miles),   2)            as avg_distance_miles,
        round(avg(avg_speed_mph),         2)            as avg_speed_mph,

        -- ── Top zone ──────────────────────────────────────────────────────
        mode() within group (order by pickup_location_id) as top_pickup_zone_id

    from trips
    group by
        pickup_hour,
        pickup_day_of_week,
        day_of_week_label,
        time_of_day

)

select
    *,
    -- Pct share of trips in that hour across all hours
    round(
        total_trips::numeric
        / nullif(sum(total_trips) over (), 0) * 100,
    2)                                                  as trip_share_pct

from hourly_agg
order by
    pickup_day_of_week,
    pickup_hour
