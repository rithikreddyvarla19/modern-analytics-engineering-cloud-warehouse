from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_ROOT = Path(__file__).resolve().parents[1]

default_args = {
    "owner": "analytics-engineering",
    "retries": 1,
    "retry_delay": timedelta(minutes=15),
}


with DAG(
    dag_id="modern_cloud_warehouse_daily_refresh",
    default_args=default_args,
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule="30 4 * * *",
    catchup=False,
    tags=["snowflake", "dbt", "finance", "marketing"],
) as dag:
    generate_extracts = BashOperator(
        task_id="generate_extracts",
        bash_command=f"cd {PROJECT_ROOT} && python src/generate_synthetic_data.py",
    )

    pyspark_incremental_elt = BashOperator(
        task_id="pyspark_incremental_elt",
        bash_command=f"cd {PROJECT_ROOT} && spark-submit src/etl/pyspark_incremental_elt.py",
    )

    data_quality = BashOperator(
        task_id="great_expectations_checks",
        bash_command=f"cd {PROJECT_ROOT} && python data_quality/run_quality_checks.py",
    )

    dbt_source_freshness = BashOperator(
        task_id="dbt_source_freshness",
        bash_command=f"cd {PROJECT_ROOT / 'dbt'} && dbt source freshness",
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"cd {PROJECT_ROOT / 'dbt'} && dbt build",
    )

    (
        generate_extracts
        >> pyspark_incremental_elt
        >> data_quality
        >> dbt_source_freshness
        >> dbt_build
    )
