"""
etl/transform.py
────────────────
Transform layer: clean, validate, and enrich the raw NYC taxi data
before loading it into the PostgreSQL raw schema.
"""

import logging

import pandas as pd

logger = logging.getLogger(__name__)


def transform_taxi_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and enrich raw yellow taxi trip data.

    Steps:
      1. Normalise column names to snake_case
      2. Cast timestamp columns
      3. Remove records with invalid values
      4. Compute derived columns (duration, time-of-day, etc.)

    Args:
        df: Raw DataFrame from extract layer.

    Returns:
        Cleaned & enriched DataFrame ready for loading.
    """
    logger.info(f"Starting transformation. Input: {df.shape[0]:,} rows")

    # ── 1. Normalise column names ─────────────────────────────────────────
    df.columns = [c.lower().strip().replace(" ", "_") for c in df.columns]

    # ── 2. Cast timestamps ────────────────────────────────────────────────
    for col in ("tpep_pickup_datetime", "tpep_dropoff_datetime"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # ── 3. Remove nulls in critical columns ───────────────────────────────
    critical_cols = ["tpep_pickup_datetime", "tpep_dropoff_datetime", "fare_amount"]
    df = df.dropna(subset=[c for c in critical_cols if c in df.columns]).copy()

    # ── 4. Filter invalid business values ────────────────────────────────
    df = df[
        (df["fare_amount"] > 0)
        & (df["trip_distance"] > 0)
        & (df["passenger_count"].between(1, 6))
    ].copy()

    # ── 5. Compute trip duration ──────────────────────────────────────────
    df["trip_duration_minutes"] = (
        (df["tpep_dropoff_datetime"] - df["tpep_pickup_datetime"])
        .dt.total_seconds()
        .div(60)
        .round(2)
    )

    # Keep only sensible durations: 1 min → 6 hours
    df = df[df["trip_duration_minutes"].between(1, 360)].copy()

    # ── 6. Time-dimension columns ─────────────────────────────────────────
    df["pickup_date"] = df["tpep_pickup_datetime"].dt.date
    df["pickup_hour"] = df["tpep_pickup_datetime"].dt.hour
    df["pickup_day_of_week"] = df["tpep_pickup_datetime"].dt.dayofweek  # Mon=0
    df["pickup_month"] = df["tpep_pickup_datetime"].dt.month

    df["time_of_day"] = df["pickup_hour"].map(_time_of_day)

    # ── 7. Ensure total_amount column exists ──────────────────────────────
    if "total_amount" not in df.columns:
        df["total_amount"] = (
            df.get("fare_amount", 0)
            + df.get("tip_amount", 0)
            + df.get("tolls_amount", 0)
        )

    logger.info(
        f"Transformation complete. Output: {len(df):,} rows "
        f"(removed {df.shape[0] - len(df):,} invalid records)"
    )
    return df.reset_index(drop=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _time_of_day(hour: int) -> str:
    """Map hour (0–23) to a human-readable time-of-day bucket."""
    if 5 <= hour < 12:
        return "Morning"
    elif 12 <= hour < 17:
        return "Afternoon"
    elif 17 <= hour < 21:
        return "Evening"
    else:
        return "Night"
