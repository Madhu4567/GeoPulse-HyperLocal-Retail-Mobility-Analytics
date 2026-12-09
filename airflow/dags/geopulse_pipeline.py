"""
GeoPulse Apache Airflow DAG: geopulse_pipeline
==============================================
Orchestrates the end-to-end Hyper-Local Retail Mobility Analytics workflow:
  1. validate_input_datasets
  2. preprocess_gps_data
  3. execute_spatial_processing
  4. prepare_commercial_zoning
  5. run_dbt_transformations
  6. run_footfall_analytics
  7. run_catchment_analysis
  8. run_catchment_overlap
  9. run_cannibalization_analysis
 10. validate_analytical_outputs
 11. prepare_dashboard_datasets
"""

from datetime import datetime, timedelta
from pathlib import Path
import logging
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from airflow.pipeline_tasks import (
    task_validate_input_datasets,
    task_preprocess_gps_data,
    task_spatial_processing,
    task_prepare_commercial_zoning,
    task_run_dbt_transformations,
    task_footfall_analytics,
    task_catchment_analysis,
    task_catchment_overlap,
    task_cannibalization_analysis,
    task_validate_analytical_outputs,
    task_prepare_dashboard_datasets,
)

logger = logging.getLogger("geopulse.airflow.dag")


def on_task_failure_callback(context):
    """Structured failure handler logged when an Airflow task fails."""
    ti = context.get("task_instance")
    dag_id = ti.dag_id if ti else "geopulse_pipeline"
    task_id = ti.task_id if ti else "unknown_task"
    exc = context.get("exception")
    logger.error("Task failed in DAG=%s, Task=%s, Error=%s", dag_id, task_id, exc)


default_args = {
    "owner": "geopulse_data_engineering",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
    "on_failure_callback": on_task_failure_callback,
}

DAG_ID = "geopulse_pipeline"
SCHEDULE_INTERVAL = "0 2 * * *"  # Daily at 02:00 UTC

TASK_CHAIN = [
    ("validate_input_datasets", task_validate_input_datasets),
    ("preprocess_gps_data", task_preprocess_gps_data),
    ("execute_spatial_processing", task_spatial_processing),
    ("prepare_commercial_zoning", task_prepare_commercial_zoning),
    ("run_dbt_transformations", task_run_dbt_transformations),
    ("run_footfall_analytics", task_footfall_analytics),
    ("run_catchment_analysis", task_catchment_analysis),
    ("run_catchment_overlap", task_catchment_overlap),
    ("run_cannibalization_analysis", task_cannibalization_analysis),
    ("validate_analytical_outputs", task_validate_analytical_outputs),
    ("prepare_dashboard_datasets", task_prepare_dashboard_datasets),
]

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator

    with DAG(
        dag_id=DAG_ID,
        default_args=default_args,
        description="End-to-end GeoPulse retail mobility, spatial, dbt, catchment, cannibalization & dashboard pipeline",
        schedule=SCHEDULE_INTERVAL,
        start_date=datetime(2026, 11, 15),
        catchup=False,
        max_active_runs=1,
        tags=["geopulse", "geospatial", "retail", "dbt", "keplergl"],
    ) as dag:
        t_validate_inputs = PythonOperator(task_id="validate_input_datasets", python_callable=task_validate_input_datasets)
        t_preprocess = PythonOperator(task_id="preprocess_gps_data", python_callable=task_preprocess_gps_data)
        t_spatial = PythonOperator(task_id="execute_spatial_processing", python_callable=task_spatial_processing)
        t_zoning = PythonOperator(task_id="prepare_commercial_zoning", python_callable=task_prepare_commercial_zoning)
        t_dbt = PythonOperator(task_id="run_dbt_transformations", python_callable=task_run_dbt_transformations)
        t_footfall = PythonOperator(task_id="run_footfall_analytics", python_callable=task_footfall_analytics)
        t_catchment = PythonOperator(task_id="run_catchment_analysis", python_callable=task_catchment_analysis)
        t_overlap = PythonOperator(task_id="run_catchment_overlap", python_callable=task_catchment_overlap)
        t_cannibalization = PythonOperator(task_id="run_cannibalization_analysis", python_callable=task_cannibalization_analysis)
        t_validate_outputs = PythonOperator(task_id="validate_analytical_outputs", python_callable=task_validate_analytical_outputs)
        t_dashboard = PythonOperator(task_id="prepare_dashboard_datasets", python_callable=task_prepare_dashboard_datasets)

        (
            t_validate_inputs
            >> t_preprocess
            >> t_spatial
            >> t_zoning
            >> t_dbt
            >> t_footfall
            >> t_catchment
            >> t_overlap
            >> t_cannibalization
            >> t_validate_outputs
            >> t_dashboard
        )

except ImportError:
    # Allows static DAG validation and local orchestration on native Windows environments
    # where the Apache Airflow scheduler daemon is not natively installed.
    dag = None
