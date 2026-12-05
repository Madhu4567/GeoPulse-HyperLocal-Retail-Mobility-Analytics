"""
Filter Behavior Tests for GeoPulse Dashboard
============================================
Confirms all 7 global dashboard filters mutate KPIs, charts data,
store/zone tables, and map layer inputs consistently.
"""

import unittest
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from dashboard.data.data_loader import load_dashboard_data
from dashboard.components.filters import FilterState, apply_filters
from dashboard.components.kpi_cards import compute_kpis


class TestDashboardFilters(unittest.TestCase):
    """Tests that each global filter changes target datasets and KPIs accurately."""

    @classmethod
    def setUpClass(cls):
        cls.bundle = load_dashboard_data(force_refresh=True)
        cls.base_kpis = compute_kpis(cls.bundle)

    def test_date_range_filter_changes_visits_and_gps(self):
        filtered = apply_filters(self.bundle, FilterState(date_range=("2026-11-01", "2026-11-02")))
        kpis = compute_kpis(filtered)
        self.assertLess(kpis["total_visits"], self.base_kpis["total_visits"])
        self.assertGreater(kpis["total_visits"], 0)
        self.assertTrue((filtered.visits["visit_date"] <= "2026-11-02").all())
        self.assertTrue((filtered.gps_aggregated["obs_date"] <= "2026-11-02").all())

    def test_store_filter_single_and_multi(self):
        filtered_one = apply_filters(self.bundle, FilterState(stores=["STR_021"]))
        self.assertEqual(len(filtered_one.stores), 1)
        self.assertTrue((filtered_one.visits["store_id"] == "STR_021").all())
        # Single store keeps all 25 peer pairs involving STR_021
        self.assertEqual(len(filtered_one.cannibalization_scores), 25)

        filtered_two = apply_filters(self.bundle, FilterState(stores=["STR_021", "STR_028"]))
        self.assertEqual(len(filtered_two.stores), 2)
        self.assertEqual(len(filtered_two.cannibalization_scores), 1)

    def test_category_filter(self):
        filtered = apply_filters(self.bundle, FilterState(store_categories=["Cafe & Bakery"]))
        self.assertGreater(len(filtered.stores), 0)
        self.assertLess(len(filtered.stores), 26)
        self.assertTrue((filtered.stores["store_category"] == "Cafe & Bakery").all())

    def test_commercial_zone_filter(self):
        filtered = apply_filters(self.bundle, FilterState(commercial_zones=["ZN_001"]))
        self.assertEqual(len(filtered.zones), 1)
        self.assertTrue((filtered.stores["zone_id"] == "ZN_001").all())

    def test_catchment_profile_and_tier_filter(self):
        filtered = apply_filters(
            self.bundle,
            FilterState(
                catchment_profiles=["Hyper-Local (Walkable)"],
                catchment_tiers=["primary"],
            ),
        )
        self.assertEqual(len(filtered.stores), 14)
        self.assertTrue((filtered.catchment_geometries["catchment_tier"] == "primary").all())
        self.assertEqual(len(filtered.catchment_geometries), 14)

    def test_cannibalization_risk_filter(self):
        filtered = apply_filters(self.bundle, FilterState(risk_tiers=["High Risk"]))
        self.assertEqual(len(filtered.cannibalization_scores), 3)
        self.assertTrue((filtered.cannibalization_scores["risk_tier"] == "High Risk").all())
        self.assertEqual(len(filtered.catchment_overlap), 3)

    def test_geographic_region_filter(self):
        filtered = apply_filters(self.bundle, FilterState(regions=["SoHo"]))
        self.assertGreater(len(filtered.stores), 0)
        self.assertTrue((filtered.stores["region"] == "SoHo").all())
        self.assertEqual(len(filtered.zones), 1)
        self.assertEqual(filtered.zones["zone_id"].iloc[0], "ZN_002")


if __name__ == "__main__":
    unittest.main()
