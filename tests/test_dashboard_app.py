"""
Dashboard Application & Chart Tests for GeoPulse
================================================
Verifies Plotly chart construction, Streamlit app startup/section navigation,
and interactive UI resilience.
"""

import unittest
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from dashboard.data.data_loader import load_dashboard_data


class TestDashboardChartsAndApp(unittest.TestCase):
    """Tests Plotly charts and Streamlit AppTest execution across all 5 sections."""

    @classmethod
    def setUpClass(cls):
        cls.bundle = load_dashboard_data(force_refresh=True)

    def test_plotly_charts_generate_valid_figures(self):
        try:
            from dashboard.components import charts
        except ImportError as exc:
            self.skipTest(f"plotly not yet installed: {exc}")

        figs = [
            charts.chart_store_footfall_comparison(self.bundle.store_footfall),
            charts.chart_zone_footfall_comparison(self.bundle.zone_footfall),
            charts.chart_hourly_footfall(self.bundle.visits),
            charts.chart_daily_footfall_trend(self.bundle.visits),
            charts.chart_weekday_vs_weekend(self.bundle.visits),
            charts.chart_distance_band_distribution(self.bundle.distance_catchment),
            charts.chart_catchment_profile_comparison(self.bundle.catchment_summary),
            charts.chart_visitor_origin_zones(self.bundle.visitor_origin),
            charts.chart_cannibalization_risk_distribution(self.bundle.cannibalization_scores),
            charts.chart_top_cannibalization_pairs(self.bundle.cannibalization_scores),
            charts.chart_overlap_vs_shared_visitors(self.bundle.cannibalization_scores),
        ]
        for fig in figs:
            self.assertGreater(len(fig.data), 0, "Plotly figure must contain at least one trace")

    def test_streamlit_app_renders_all_sections(self):
        try:
            from streamlit.testing.v1 import AppTest
            import plotly  # noqa: F401
            import keplergl  # noqa: F401
        except ImportError as exc:
            self.skipTest(f"Dashboard runtime dependencies not installed: {exc}")

        at = AppTest.from_file(str(BASE_DIR / "dashboard" / "app.py"), default_timeout=30)
        at.run()
        self.assertFalse(at.exception, f"AppTest raised exception on Executive Overview: {at.exception}")
        self.assertGreaterEqual(len(at.metric), 6)

        sections = [
            "Footfall Analytics",
            "Geographic Analysis",
            "Catchment Analysis",
            "Cannibalization Analysis",
        ]
        for sec in sections:
            at.sidebar.radio[0].set_value(sec).run()
            self.assertFalse(at.exception, f"AppTest raised exception on section '{sec}': {at.exception}")


if __name__ == "__main__":
    unittest.main()
