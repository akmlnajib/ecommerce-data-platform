-- models/mart/mart_daily_summary.sql
-- ────────────────────────────────────────────────────────────────────────────
-- Mart model: daily KPI summary — trips, revenue, distance, tips.
-- One row per pickup date. Used for trend charts in Superset.
-- ────────────────────────────────────────────────────────────────────────────

{{ config(
    materialized = 'table',
    schema       = 'mart',
    tags         = ['mart', 'daily']
) }}

with trips as (

    select * from {{ ref('int_taxi_trips') }}

),

daily_agg as (

    select
        pickup_date,

        -- ── Volume ─────────────────────────────────────────────────────────
        count(*)                                                as total_trips,
        sum(passenger_count)                                    as total_passengers,

        -- ── Revenue ────────────────────────────────────────────────────────
        round(sum(total_amount),     2)                         as total_revenue,
        round(avg(total_amount),     2)                         as avg_fare_per_trip,
        round(sum(tip_amount),       2)                         as total_tips,
        round(avg(tip_percentage),   2)                         as avg_tip_pct,

        -- ── Distance ───────────────────────────────────────────────────────
        round(sum(trip_distance_miles), 2)                      as total_distance_miles,
        round(avg(trip_distance_miles), 2)                      as avg_distance_miles,

        -- ── Duration ───────────────────────────────────────────────────────
        round(avg(trip_duration_minutes), 2)                    as avg_trip_duration_min,

        -- ── Speed ──────────────────────────────────────────────────────────
        round(avg(avg_speed_mph), 2)                            as avg_speed_mph,

        -- ── Payment split ──────────────────────────────────────────────────
        count(*) filter (where payment_type_label = 'Credit Card')  as credit_card_trips,
        count(*) filter (where payment_type_label = 'Cash')         as cash_trips,

        -- ── Time-of-day breakdown ──────────────────────────────────────────
        count(*) filter (where time_of_day = 'Morning')             as morning_trips,
        count(*) filter (where time_of_day = 'Afternoon')           as afternoon_trips,
        count(*) filter (where time_of_day = 'Evening')             as evening_trips,
        count(*) filter (where time_of_day = 'Night')               as night_trips

    from trips
    group by pickup_date

)

select
    *,
    -- Revenue growth vs. previous day (for sparkline charts)
    lag(total_revenue) over (order by pickup_date)              as prev_day_revenue,
    round(
        (total_revenue - lag(total_revenue) over (order by pickup_date))
        / nullif(lag(total_revenue) over (order by pickup_date), 0) * 100,
    2)                                                          as revenue_growth_pct

from daily_agg
order by pickup_date
