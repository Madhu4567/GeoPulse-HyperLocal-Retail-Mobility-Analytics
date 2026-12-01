"""
Unit Tests for Shared Visitor Analysis
======================================
"""

import unittest
from pathlib import Path
import pandas as pd

import sys
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from analytics.cannibalization.shared_visitor_analysis import SharedVisitorAnalyzer


class TestSharedVisitorAnalysis(unittest.TestCase):
    """Tests co-visitation detection, patron overlap rates, and Jaccard similarity."""

    def test_shared_visitor_dataset(self):
        csv_path = BASE_DIR / "data" / "processed" / "shared_visitor_analysis.csv"
        self.assertTrue(csv_path.exists(), "shared_visitor_analysis.csv should exist")

        df = pd.read_csv(csv_path)
        self.assertEqual(len(df), 325, "Should have 325 unique store pairs")

        cols = [
            "store_a_id", "store_b_id", "store_a_visitors", "store_b_visitors",
            "shared_visitors", "shared_visitor_pct_a", "shared_visitor_pct_b",
            "avg_shared_visitor_pct", "jaccard_similarity"
        ]
        for col in cols:
            self.assertIn(col, df.columns)

        # Shared visitors cannot exceed individual store visitors
        self.assertTrue((df["shared_visitors"] <= df["store_a_visitors"]).all())
        self.assertTrue((df["shared_visitors"] <= df["store_b_visitors"]).all())

        # Jaccard similarity in [0, 1]
        self.assertTrue((df["jaccard_similarity"] >= 0.0).all())
        self.assertTrue((df["jaccard_similarity"] <= 1.0).all())

        # Mathematical verification of Jaccard formula:
        # J = shared / (visitors_a + visitors_b - shared)
        sample = df[df["shared_visitors"] > 0].iloc[0]
        sa = sample["store_a_visitors"]
        sb = sample["store_b_visitors"]
        inter = sample["shared_visitors"]
        expected_jaccard = round(inter / (sa + sb - inter), 4)
        self.assertAlmostEqual(sample["jaccard_similarity"], expected_jaccard, places=4)


if __name__ == "__main__":
    unittest.main()
