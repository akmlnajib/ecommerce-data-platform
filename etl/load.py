"""
etl/load.py
───────────
Load layer: writes the cleaned DataFrame into PostgreSQL raw schema.
"""

import logging
import os

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)


# ── Connection factory ────────────────────────────────────────────────────────

def get_engine() -> Engine:
    """Build SQLAlchemy engine from environment variables."""
    host     = os.getenv("WAREHOUSE_HOST",     "postgres")
    port     = os.getenv("WAREHOUSE_PORT",     "5432")
    db       = os.getenv("WAREHOUSE_DB",       "warehouse")
    user     = os.getenv("WAREHOUSE_USER",     "warehouse")
    password = os.getenv("WAREHOUSE_PASSWORD", "warehouse123")

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    logger.info(f"Connecting to: postgresql://{user}@{host}:{port}/{db}")
    return create_engine(url, pool_pre_ping=True)


def ensure_schemas(engine: Engine) -> None:
    """Create warehouse schemas if they don't exist (idempotent)."""
    schemas = ["raw", "staging", "intermediate", "mart"]
    with engine.begin() as conn:
        for schema in schemas:
            conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema}"))
    logger.info(f"Verified schemas: {', '.join(schemas)}")


# ── Main load function ────────────────────────────────────────────────────────

def load_to_raw(
    df: pd.DataFrame,
    table_name: str = "yellow_taxi_trips",
    if_exists: str = "replace",
    chunk_size: int = 10_000,
) -> int:
    """
    Load a DataFrame into the raw schema in PostgreSQL.

    Args:
        df:         Cleaned DataFrame from transform layer.
        table_name: Target table name inside raw schema.
        if_exists:  'replace' (default) or 'append'.
        chunk_size: Number of rows per INSERT batch.

    Returns:
        Number of rows written.
    """
    engine = get_engine()
    ensure_schemas(engine)

    logger.info(f"Loading {len(df):,} rows → raw.{table_name}  (if_exists={if_exists})")

    df.to_sql(
        name=table_name,
        con=engine,
        schema="raw",
        if_exists=if_exists,
        index=False,
        chunksize=chunk_size,
        method="multi",
    )

    # Quick verification count
    with engine.connect() as conn:
        result = conn.execute(text(f"SELECT COUNT(*) FROM raw.{table_name}"))
        row_count = result.scalar()

    logger.info(f"Load complete. Rows in raw.{table_name}: {row_count:,}")
    return row_count
