"""
dags/dag_taxi_ingestion.py
──────────────────────────
DAG 1 — Taxi Ingestion Pipeline
Reads yellow_tripdata_2025-07.parquet, cleans the data,
loads it to PostgreSQL (raw schema), then validates quality.

Trigger: Manual (or set schedule_interval='@daily' for automation)
"""

import sys
from datetime import datetime, timedelta

sys.path.insert(0, "/opt/airflow")

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator

# ── Default args ──────────────────────────────────────────────────────────────
DEFAULT_ARGS = {
    "owner": "Akmal",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": False,
    "email_on_retry": False,
}


# ── Task functions ────────────────────────────────────────────────────────────

def task_extract(**context) -> int:
    """Read parquet and push row count to XCom."""
    from etl.extract import extract_parquet

    df = extract_parquet()
    context["ti"].xcom_push(key="raw_row_count", value=len(df))
    return len(df)


def task_transform(**context) -> int:
    """Extract → Transform and push clean row count to XCom."""
    from etl.extract import extract_parquet
    from etl.transform import transform_taxi_data

    df_raw = extract_parquet()
    df_clean = transform_taxi_data(df_raw)
    context["ti"].xcom_push(key="clean_row_count", value=len(df_clean))
    return len(df_clean)


def task_load(**context) -> int:
    """Extract → Transform → Load to raw.yellow_taxi_trips."""
    from etl.extract import extract_parquet
    from etl.load import load_to_raw
    from etl.transform import transform_taxi_data

    df_raw = extract_parquet()
    df_clean = transform_taxi_data(df_raw)
    rows_written = load_to_raw(df_clean)
    context["ti"].xcom_push(key="rows_written", value=rows_written)
    return rows_written


def task_data_quality(**context) -> None:
    """
    SQL-based data quality checks on raw.yellow_taxi_trips.
    Raises ValueError if any check fails.
    """
    import os

    from sqlalchemy import create_engine, text

    host     = os.getenv("WAREHOUSE_HOST",     "postgres")
    port     = os.getenv("WAREHOUSE_PORT",     "5432")
    db       = os.getenv("WAREHOUSE_DB",       "warehouse")
    user     = os.getenv("WAREHOUSE_USER",     "warehouse")
    password = os.getenv("WAREHOUSE_PASSWORD", "warehouse123")

    engine = create_engine(
        f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    )

    with engine.connect() as conn:
        row = conn.execute(text("""
            SELECT
                COUNT(*)                                                        AS total_rows,
                SUM(CASE WHEN tpep_pickup_datetime  IS NULL THEN 1 ELSE 0 END) AS null_pickup,
                SUM(CASE WHEN tpep_dropoff_datetime IS NULL THEN 1 ELSE 0 END) AS null_dropoff,
                SUM(CASE WHEN fare_amount           <= 0    THEN 1 ELSE 0 END) AS invalid_fare,
                SUM(CASE WHEN trip_distance         <= 0    THEN 1 ELSE 0 END) AS invalid_distance,
                SUM(CASE WHEN passenger_count NOT BETWEEN 1 AND 6
                                                           THEN 1 ELSE 0 END) AS invalid_passengers,
                SUM(CASE WHEN total_amount          <= 0    THEN 1 ELSE 0 END) AS invalid_total
            FROM raw.yellow_taxi_trips
        """)).fetchone()

    checks = {
        "no_null_pickup_datetime":   row[1] == 0,
        "no_null_dropoff_datetime":  row[2] == 0,
        "fare_amount_positive":      row[3] == 0,
        "trip_distance_positive":    row[4] == 0,
        "passenger_count_valid":     row[5] == 0,
        "total_amount_positive":     row[6] == 0,
    }

    failed = [name for name, passed in checks.items() if not passed]

    if failed:
        raise ValueError(
            f"Data quality FAILED — {len(failed)} check(s): {failed}"
        )

    print(
        f"All {len(checks)} data quality checks PASSED! "
        f"Total rows validated: {row[0]:,}"
    )


# ── DAG definition ────────────────────────────────────────────────────────────
with DAG(
    dag_id="taxi_ingestion_pipeline",
    description="Ingest NYC Yellow Taxi parquet data into PostgreSQL warehouse",
    default_args=DEFAULT_ARGS,
    schedule_interval=None,          # Manual trigger; change to '@daily' for scheduling
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["ingestion", "etl", "taxi", "layer-raw"],
    doc_md="""
## Taxi Ingestion Pipeline

**Purpose**: Load raw NYC Yellow Taxi data from a Parquet file into
the PostgreSQL data warehouse (raw schema).

**Steps**:
1. `extract` — Read Parquet from `data/raw/`
2. `transform` — Clean & enrich the data
3. `load` — Write to `warehouse.raw.yellow_taxi_trips`
4. `data_quality` — SQL-based validation checks
    """,
) as dag:

    start = EmptyOperator(task_id="start")

    extract = PythonOperator(
        task_id="extract_parquet",
        python_callable=task_extract,
        doc_md="Read raw Parquet file and report row count.",
    )

    transform = PythonOperator(
        task_id="transform_data",
        python_callable=task_transform,
        doc_md="Clean, filter, and enrich data.",
    )

    load = PythonOperator(
        task_id="load_to_warehouse",
        python_callable=task_load,
        doc_md="Write cleaned data to raw.yellow_taxi_trips.",
    )

    quality_check = PythonOperator(
        task_id="data_quality_check",
        python_callable=task_data_quality,
        doc_md="Run SQL-based data quality assertions.",
    )

    end = EmptyOperator(task_id="end")

    # ── Pipeline order ────────────────────────────────────────
    start >> extract >> transform >> load >> quality_check >> end
