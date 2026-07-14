"""
etl/extract.py
──────────────
Extract layer: reads the raw Parquet file from the data/raw directory.
"""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

# ── Path configuration ────────────────────────────────────────────────────────
RAW_DATA_PATH = Path("/opt/airflow/data/raw")
DEFAULT_FILENAME = "yellow_tripdata_2025-07.parquet"


def extract_parquet(filename: str = DEFAULT_FILENAME) -> pd.DataFrame:
    """
    Read a Parquet file from data/raw and return a DataFrame.

    Args:
        filename: Name of the Parquet file (relative to data/raw/).

    Returns:
        Raw DataFrame with all original columns.

    Raises:
        FileNotFoundError: If the file doesn't exist.
    """
    filepath = RAW_DATA_PATH / filename

    if not filepath.exists():
        raise FileNotFoundError(
            f"Parquet file not found: {filepath}\n"
            f"Please place '{filename}' inside the data/raw/ directory."
        )

    logger.info(f"Reading file: {filepath}")
    df = pd.read_parquet(filepath)

    logger.info(
        f"Extracted {len(df):,} rows × {len(df.columns)} columns "
        f"(memory: {df.memory_usage(deep=True).sum() / 1_048_576:.1f} MB)"
    )
    return df


def get_parquet_schema(filename: str = DEFAULT_FILENAME) -> dict:
    """Return column names and dtypes without loading the full file."""
    import pyarrow.parquet as pq

    filepath = RAW_DATA_PATH / filename
    schema = pq.read_schema(filepath)
    return {field.name: str(field.type) for field in schema}
