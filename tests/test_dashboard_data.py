"""
Integration & Data Validation Tests for GeoPulse Dashboard
==========================================================
Verifies dataset loading, schema validation, missing dataset handling,
privacy aggregation, and exact KPI parity with Phase 2-4 outputs.
"""

import unittest
from pathlib import Path
import sys
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from dashboard.data.data_loader import load_dashboard_data
from dashboard.data.data_validator import validate_dataset
from dashboard.components.kpi_cards import compute_kpis


class TestDashboardDataIntegration(unittest.TestCase):
    """Tests dashboard data loading, validation, and KPI consistency."""

    @classmethod
    def setUpClass(cls):
        cls.bundle = load_dashboard_data(force_refresh=True)

    def test_all_datasets_loaded_and_valid(self):
        self.assertEqual(len(self.bundle.missing_or_invalid_datasets()), 0)
        self.assertEqual(len(self.bundle.stores), 26)
        self.assertEqual(len(self.bundle.visits), 3487)
        self.assertEqual(len(self.bundle.zones), 6)
        self.assertEqual(len(self.bundle.catchment_geometries), 78)
        self.assertEqual(len(self.bundle.catchment_overlap), 325)
        self.assertEqual(len(self.bundle.cannibalization_scores), 325)
        self.assertEqual(len(self.bundle.store_cannibalization_summary), 26)

    def test_gps_layer_preserves_privacy(self):
        # Raw user_id / location_id must never appear in aggregated GPS map dataset
        self.assertFalse(self.bundle.gps_aggregated.empty)
        self.assertNotIn("user_id", self.bundle.gps_aggregated.columns)
        self.assertNotIn("location_id", self.bundle.gps_aggregated.columns)
        self.assertIn("observation_count", self.bundle.gps_aggregated.columns)
        self.assertIn("data_source", self.bundle.gps_aggregated.columns)
        # Aggregated observations sum equals cleaned GPS mobility rows (22,991)
        self.assertEqual(int(self.bundle.gps_aggregated["observation_count"].sum()), 22991)

    def test_kpi_exact_parity_with_dbt_and_phase4(self):
        kpis = compute_kpis(self.bundle)
        mart_sf = pd.read_csv(BASE_DIR / "data" / "processed" / "marts" / "mart_store_footfall.csv")
        risk_df = pd.read_csv(BASE_DIR / "data" / "processed" / "cannibalization_risk_scores.csv")
        visits_df = pd.read_csv(BASE_DIR / "data" / "processed" / "detected_store_visits.csv")

        self.assertEqual(kpis["total_stores"], len(mart_sf))
        self.assertEqual(kpis["total_visits"], int(mart_sf["total_visits"].sum()))
        self.assertEqual(kpis["unique_visitors"], int(visits_df["user_id"].nunique()))
        self.assertEqual(kpis["total_commercial_zones"], 6)
        self.assertAlmostEqual(kpis["avg_dwell_time_minutes"], round(visits_df["dwell_time_minutes"].mean(), 2), places=2)
        self.assertEqual(kpis["high_risk_store_pairs"], int((risk_df["risk_tier"] == "High Risk").sum()))

    def test_validator_handles_missing_and_invalid_inputs(self):
        df_none, res_none = validate_dataset(None, "missing_ds", ["col_a"])
        self.assertFalse(res_none.is_valid)
        self.assertTrue(df_none.empty)

        df_empty, res_empty = validate_dataset(pd.DataFrame(), "empty_ds", ["col_a"])
        self.assertFalse(res_empty.is_valid)

        bad_coords = pd.DataFrame({"latitude": [40.75, 195.0], "longitude": [-73.98, -73.98]})
        clean_df, res_coords = validate_dataset(
            bad_coords, "coords_ds", ["latitude", "longitude"], lat_col="latitude", lon_col="longitude"
        )
        self.assertTrue(res_coords.is_valid)
        self.assertEqual(res_coords.invalid_coordinates, 1)
        self.assertEqual(len(clean_df), 1)


if __name__ == "__main__":
    unittest.main()
