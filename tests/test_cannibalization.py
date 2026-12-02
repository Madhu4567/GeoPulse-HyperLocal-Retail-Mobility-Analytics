"""
Unit Tests for Cannibalization Risk Scoring & Summaries
======================================================
"""

import unittest
from pathlib import Path
import pandas as pd

import sys
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from analytics.cannibalization.store_pair_generation import StorePairGenerator
from analytics.cannibalization.risk_scoring import CannibalizationRiskScorer
from analytics.cannibalization.store_risk_summary import StoreRiskSummarizer


class TestCannibalizationRisk(unittest.TestCase):
    """Tests pair generation, risk scoring formulas, and store risk summaries."""

    def test_store_pair_generation_completeness(self):
        generator = StorePairGenerator()
        df_pairs = generator.generate_pairs()
        # 26 active stores -> 26*25/2 = 325 pairs
        self.assertEqual(len(df_pairs), 325)
        self.assertTrue((df_pairs["store_a_id"] < df_pairs["store_b_id"]).all())

        self.assertIn("distance_km", df_pairs.columns)
        self.assertIn("is_same_category", df_pairs.columns)
        self.assertIn("is_same_brand", df_pairs.columns)
        self.assertIn("is_same_commercial_zone", df_pairs.columns)

    def test_risk_scores_dataset(self):
        csv_path = BASE_DIR / "data" / "processed" / "cannibalization_risk_scores.csv"
        self.assertTrue(csv_path.exists(), "cannibalization_risk_scores.csv should exist")

        df = pd.read_csv(csv_path)
        self.assertEqual(len(df), 325)

        # Risk score bounded [0, 100]
        self.assertTrue((df["cannibalization_risk_score"] >= 0.0).all())
        self.assertTrue((df["cannibalization_risk_score"] <= 100.0).all())

        # Risk tiers
        valid_tiers = {"High Risk", "Medium Risk", "Low Risk"}
        for t in df["risk_tier"].unique():
            self.assertIn(t, valid_tiers)

        # High risk threshold >= 60.0
        high_risk_rows = df[df["risk_tier"] == "High Risk"]
        self.assertTrue((high_risk_rows["cannibalization_risk_score"] >= 60.0).all())

    def test_store_cannibalization_summary(self):
        csv_path = BASE_DIR / "data" / "processed" / "store_cannibalization_summary.csv"
        self.assertTrue(csv_path.exists(), "store_cannibalization_summary.csv should exist")

        df = pd.read_csv(csv_path)
        self.assertEqual(len(df), 26, "Should contain exactly 26 active stores")

        cols = [
            "store_id", "store_name", "store_category", "total_evaluated_peers",
            "high_risk_pair_count", "same_category_high_risk_count",
            "medium_risk_pair_count", "low_risk_pair_count",
            "max_cannibalization_risk_score", "highest_risk_peer_store_name",
            "overall_store_vulnerability"
        ]
        for col in cols:
            self.assertIn(col, df.columns)

        # Each store evaluates 25 peers
        self.assertTrue((df["total_evaluated_peers"] == 25).all())

        # Sum of high + med + low equals 25
        pair_sum = df["high_risk_pair_count"] + df["medium_risk_pair_count"] + df["low_risk_pair_count"]
        self.assertTrue((pair_sum == 25).all())


if __name__ == "__main__":
    unittest.main()
