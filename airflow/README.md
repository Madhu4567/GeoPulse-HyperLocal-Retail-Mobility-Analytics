# GeoPulse Apache Airflow Orchestration

## Environment Note (Windows vs. Linux/Docker)
Apache Airflow's scheduler and webserver do not run natively on Windows without **WSL2** or **Docker**.  
To support seamless cross-platform development, GeoPulse provides:
1. **`airflow/dags/geopulse_pipeline.py`**: Production Apache Airflow 2.x DAG (`geopulse_pipeline`) with 11 `PythonOperator` tasks, retry policies (`retries=2`), failure callbacks, and strict upstream dependencies.
2. **`airflow/pipeline_tasks.py`**: Shared, idempotent Python task functions and validation gates executed by both Airflow and the local runner.
3. **`airflow/run_local_pipeline.py`**: Native Windows/Python local orchestrator that validates the DAG AST/structure and executes the entire 11-stage end-to-end pipeline sequentially.

## Running End-to-End Locally (Windows / `.venv`)
```powershell
& 'c:\Users\yash\geoplus\.venv\Scripts\python.exe' airflow/run_local_pipeline.py
```

## Running with Apache Airflow UI (Docker / WSL2)
```bash
docker compose -f airflow/docker-compose.yml up -d
# Access Airflow Web UI at http://localhost:8080
```
