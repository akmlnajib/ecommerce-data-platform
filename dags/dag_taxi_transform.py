"""
dags/dag_taxi_transform.py
──────────────────────────
DAG 2 — Taxi Transform Pipeline
Runs dbt models in order: staging → intermediate → mart.
Should be triggered AFTER taxi_ingestion_pipeline succeeds.

Trigger: Manual (or use ExternalTaskSensor to chain after DAG 1)
"""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator

# ── Constants ─────────────────────────────────────────────────────────────────
DBT_DIR = "/opt/airflow/dbt_project"
DBT_CMD = f"cd {DBT_DIR} && dbt"
DBT_FLAGS = f"--profiles-dir {DBT_DIR} --project-dir {DBT_DIR}"

DEFAULT_ARGS = {
    "owner": "Akmal",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": False,
}


# ── DAG definition ────────────────────────────────────────────────────────────
with DAG(
    dag_id="taxi_transform_pipeline",
    description="Run dbt models to transform NYC Taxi data (staging → intermediate → mart)",
    default_args=DEFAULT_ARGS,
    schedule_interval=None,
    start_date=datetime(2025, 7, 1),
    catchup=False,
    tags=["transformation", "dbt", "taxi", "layer-mart"],
    doc_md="""
## Taxi Transform Pipeline

**Purpose**: Run dbt transformations on the raw warehouse data.

**Layers produced**:
- `staging.stg_yellow_taxi` — cleaned view of raw data
- `intermediate.int_taxi_trips` — enriched trips with derived metrics
- `mart.mart_daily_summary` — daily KPI aggregations
- `mart.mart_zone_revenue` — revenue by pickup zone
- `mart.mart_hourly_pattern` — hourly traffic patterns

**Prerequisites**: Run `taxi_ingestion_pipeline` first.
    """,
) as dag:

    start = EmptyOperator(task_id="start")

    # ── Install dbt packages ──────────────────────────────────
    dbt_deps = BashOperator(
        task_id="dbt_deps",
        bash_command=f"{DBT_CMD} deps {DBT_FLAGS}",
        doc_md="Install dbt packages from packages.yml.",
    )

    # ── Staging layer ─────────────────────────────────────────
    dbt_run_staging = BashOperator(
        task_id="dbt_run_staging",
        bash_command=f"{DBT_CMD} run --select staging {DBT_FLAGS}",
        doc_md="Materialize staging views from raw source.",
    )

    dbt_test_staging = BashOperator(
        task_id="dbt_test_staging",
        bash_command=f"{DBT_CMD} test --select staging {DBT_FLAGS}",
        doc_md="Run schema tests on staging models.",
    )

    # ── Intermediate layer ────────────────────────────────────
    dbt_run_intermediate = BashOperator(
        task_id="dbt_run_intermediate",
        bash_command=f"{DBT_CMD} run --select intermediate {DBT_FLAGS}",
        doc_md="Build intermediate enriched trips table.",
    )

    dbt_test_intermediate = BashOperator(
        task_id="dbt_test_intermediate",
        bash_command=f"{DBT_CMD} test --select intermediate {DBT_FLAGS}",
        doc_md="Run schema tests on intermediate models.",
    )

    # ── Mart layer ────────────────────────────────────────────
    dbt_run_mart = BashOperator(
        task_id="dbt_run_mart",
        bash_command=f"{DBT_CMD} run --select mart {DBT_FLAGS}",
        doc_md="Build all mart analytics tables.",
    )

    dbt_test_mart = BashOperator(
        task_id="dbt_test_mart",
        bash_command=f"{DBT_CMD} test --select mart {DBT_FLAGS}",
        doc_md="Run schema tests on mart models.",
    )

    # ── dbt docs (optional, generates lineage) ────────────────
    dbt_docs_generate = BashOperator(
        task_id="dbt_docs_generate",
        bash_command=f"{DBT_CMD} docs generate {DBT_FLAGS}",
        doc_md="Generate dbt documentation & lineage graph.",
    )

    end = EmptyOperator(task_id="end")

    # ── Pipeline order ────────────────────────────────────────
    (
        start
        >> dbt_deps
        >> dbt_run_staging
        >> dbt_test_staging
        >> dbt_run_intermediate
        >> dbt_test_intermediate
        >> dbt_run_mart
        >> dbt_test_mart
        >> dbt_docs_generate
        >> end
    )
