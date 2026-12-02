"""
Unit Tests for Catchment Overlap Analytics
=========================================
"""

import unittest
from pathlib import Path
import pandas as pd
from math import pi

import sys
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from analytics.catchment_analysis.catchment_overlap import (
    calculate_circle_intersection_area,
    CatchmentOverlapCalculator
)


class TestCatchmentOverlap(unittest.TestCase):
    """Tests circular lens intersection, overlap percentages, and IoU math."""

    def test_circular_intersection_identical_centers(self):
        # Distance = 0 -> full overlap
        r = 3.0
        expected_area = pi * r**2
        area = calculate_circle_intersection_area(0.0, r, r)
        self.assertAlmostEqual(area, expected_area, places=3)

    def test_circular_intersection_no_overlap(self):
        # Distance >= r1 + r2 -> zero overlap
        area = calculate_circle_intersection_area(6.5, 3.0, 3.0)
        self.assertEqual(area, 0.0)

    def test_circular_intersection_partial_overlap(self):
        # Distance between 0 and 2*r -> intermediate area
        area = calculate_circle_intersection_area(2.0, 3.0, 3.0)
        max_area = pi * 3.0**2
        self.assertGreater(area, 0.0)
        self.assertLess(area, max_area)

    def test_catchment_overlap_csv(self):
        csv_path = BASE_DIR / "data" / "processed" / "catchment_overlap.csv"
        self.assertTrue(csv_path.exists(), "catchment_overlap.csv should exist")

        df = pd.read_csv(csv_path)
        # For 26 stores: 26*25/2 = 325 pairs
        self.assertEqual(len(df), 325)

        required_cols = [
            "store_a_id", "store_b_id", "distance_between_stores_km",
            "intersection_area_sq_km", "store_a_overlap_percentage",
            "store_b_overlap_percentage", "intersection_over_union",
            "overlap_category"
        ]
        for col in required_cols:
            self.assertIn(col, df.columns)

        # IoU should always be in [0, 1]
        self.assertTrue((df["intersection_over_union"] >= 0.0).all())
        self.assertTrue((df["intersection_over_union"] <= 1.0).all())

        # Overlap percentage in [0, 100]
        self.assertTrue((df["store_a_overlap_percentage"] >= 0.0).all())
        self.assertTrue((df["store_a_overlap_percentage"] <= 100.0).all())


if __name__ == "__main__":
    unittest.main()
