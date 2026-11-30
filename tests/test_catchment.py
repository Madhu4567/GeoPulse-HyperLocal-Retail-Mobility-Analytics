"""
Unit Tests for Store Catchment Analysis Modules
==============================================
"""

import unittest
from pathlib import Path
import pandas as pd
import numpy as np

import sys
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from analytics.catchment_analysis.distance_catchment import DistanceCatchmentAnalyzer
from analytics.catchment_analysis.visitor_origin_analysis import VisitorOriginAnalyzer
from analytics.catchment_analysis.catchment_summary import CatchmentSummarizer


class TestDistanceCatchment(unittest.TestCase):
    """Tests distance-based catchment segmentation and band classification."""

    def setUp(self):
        self.analyzer = DistanceCatchmentAnalyzer()

    def test_assign_distance_band(self):
        self.assertEqual(self.analyzer._assign_distance_band(0.0), "Primary Catchment (0-1 km)")
        self.assertEqual(self.analyzer._assign_distance_band(0.75), "Primary Catchment (0-1 km)")
        self.assertEqual(self.analyzer._assign_distance_band(1.01), "Secondary Catchment (1-3 km)")
        self.assertEqual(self.analyzer._assign_distance_band(2.5), "Secondary Catchment (1-3 km)")
        self.assertEqual(self.analyzer._assign_distance_band(3.5), "Tertiary Catchment (3-5 km)")
        self.assertEqual(self.analyzer._assign_distance_band(4.9), "Tertiary Catchment (3-5 km)")
        self.assertEqual(self.analyzer._assign_distance_band(5.1), "Extended Catchment (> 5 km)")
        self.assertEqual(self.analyzer._assign_distance_band(12.0), "Extended Catchment (> 5 km)")

    def test_distance_catchment_output_structure(self):
        csv_path = BASE_DIR / "data" / "processed" / "distance_based_catchment.csv"
        self.assertTrue(csv_path.exists(), "distance_based_catchment.csv should exist")

        df = pd.read_csv(csv_path)
        required_cols = [
            "store_id", "store_name", "store_category", "distance_band",
            "unique_visitors", "total_visits", "visitor_percentage",
            "visit_percentage", "average_distance_km", "median_distance_km"
        ]
        for col in required_cols:
            self.assertIn(col, df.columns)

        # Check percentages sum to approx 100 per store
        store_pcts = df.groupby("store_id")["visitor_percentage"].sum()
        for s_id, total_pct in store_pcts.items():
            self.assertAlmostEqual(total_pct, 100.0, delta=0.5)


class TestVisitorOriginAndSummary(unittest.TestCase):
    """Tests visitor origin attribution and store catchment scorecard generation."""

    def test_visitor_origin_structure(self):
        csv_path = BASE_DIR / "data" / "processed" / "visitor_origin_catchment.csv"
        self.assertTrue(csv_path.exists(), "visitor_origin_catchment.csv should exist")

        df = pd.read_csv(csv_path)
        self.assertIn("origin_zone_id", df.columns)
        self.assertIn("origin_zone_name", df.columns)
        self.assertIn("unique_visitors", df.columns)
        self.assertIn("visitor_percentage", df.columns)

    def test_store_catchment_summary_card(self):
        csv_path = BASE_DIR / "data" / "processed" / "store_catchment_summary.csv"
        self.assertTrue(csv_path.exists(), "store_catchment_summary.csv should exist")

        df = pd.read_csv(csv_path)
        self.assertEqual(len(df), 26, "Should contain exactly 26 active stores")

        required_cols = [
            "store_id", "store_name", "store_category", "total_unique_visitors",
            "primary_catchment_visitors", "secondary_catchment_visitors",
            "tertiary_catchment_visitors", "extended_catchment_visitors",
            "primary_catchment_pct", "secondary_catchment_pct",
            "avg_visitor_distance_km", "catchment_profile_type"
        ]
        for col in required_cols:
            self.assertIn(col, df.columns)

        # Catchment profile types should be one of valid categories
        valid_profiles = {"Hyper-Local (Walkable)", "District-Level", "Regional Destination"}
        for p in df["catchment_profile_type"].unique():
            self.assertIn(p, valid_profiles)


if __name__ == "__main__":
    unittest.main()
