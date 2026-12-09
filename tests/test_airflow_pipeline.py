"""
Integration & Validation Tests for GeoPulse Airflow DAG & End-to-End Pipeline
=============================================================================
"""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from airflow.run_local_pipeline import validate_dag_definition, run_end_to_end_pipeline
from airflow.pipeline_tasks import (
    _assert_csv_valid,
    task_footfall_analytics,
    task_validate_analytical_outputs,
    task_prepare_dashboard_datasets,
)


class TestAirflowPipeline(unittest.TestCase):
    """Tests Airflow DAG structure, validation gates, and end-to-end integration."""

    def test_dag_definition_valid(self):
        meta = validate_dag_definition()
        self.assertEqual(meta["dag_id"], "geopulse_pipeline")
        self.assertEqual(meta["task_count"], 11)
        self.assertEqual(meta["retries"], 2)
        self.assertTrue(meta["syntax_valid"])
        self.assertTrue(meta["acyclic_dependency_chain"])

    def test_validation_gate_fails_clearly_on_missing_or_empty_file(self):
        with self.assertRaises(FileNotFoundError):
            _assert_csv_valid(BASE_DIR / "data" / "raw" / "does_not_exist.csv", ["user_id"])

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as tmp:
            tmp.write("user_id,latitude,longitude\n")
            tmp_path = Path(tmp.name)
        try:
            with self.assertRaises(ValueError):
                _assert_csv_valid(tmp_path, ["user_id", "latitude", "longitude"])
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_validation_and_dashboard_prep_tasks(self):
        ff_res = task_footfall_analytics()
        self.assertEqual(ff_res["total_verified_visits"], 3487)

        val_res = task_validate_analytical_outputs()
        self.assertEqual(val_res["integrity_status"], "PASS")
        self.assertEqual(val_res["conserved_visit_count"], 3487)

        dash_res = task_prepare_dashboard_datasets()
        self.assertTrue(dash_res["dashboard_ready"])
        self.assertEqual(dash_res["kpis"]["total_stores"], 26)
        self.assertEqual(dash_res["kpis"]["total_visits"], 3487)

    def test_end_to_end_pipeline_execution_report(self):
        report_path = BASE_DIR / "data" / "quality" / "pipeline_execution_report.json"
        if not report_path.exists():
            run_end_to_end_pipeline(output_report_path=report_path)

        data = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(data["overall_status"], "SUCCESS")
        self.assertEqual(data["tasks_executed"], 11)


if __name__ == "__main__":
    unittest.main()
