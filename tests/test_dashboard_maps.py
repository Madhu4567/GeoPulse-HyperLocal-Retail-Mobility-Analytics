"""
Map Layer & Kepler.gl Configuration Tests for GeoPulse Dashboard
================================================================
Validates all 7 Kepler.gl geospatial layers, geometric intersection polygons,
tooltip configuration, and map rendering.
"""

import unittest
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from dashboard.data.data_loader import load_dashboard_data
from dashboard.components.map_layers import build_all_map_layers
from dashboard.maps.kepler_config import build_kepler_config
from dashboard.maps.layer_config import TOOLTIP_FIELDS
from dashboard.maps.map_generator import render_kepler_html


class TestDashboardMaps(unittest.TestCase):
    """Tests all 7 map layers and Kepler.gl rendering."""

    @classmethod
    def setUpClass(cls):
        cls.bundle = load_dashboard_data(force_refresh=True)
        cls.layers = build_all_map_layers(cls.bundle)

    def test_all_seven_layers_non_empty_and_valid(self):
        expected_layers = [
            "retail_stores",
            "gps_mobility_heatmap",
            "footfall_hexagons",
            "commercial_zones",
            "store_catchments",
            "catchment_overlap",
            "cannibalization_risk",
        ]
        for key in expected_layers:
            self.assertIn(key, self.layers)
            df = self.layers[key]
            self.assertFalse(df.empty, f"Layer '{key}' should not be empty")

        # Exact row expectations
        self.assertEqual(len(self.layers["retail_stores"]), 26)
        self.assertEqual(len(self.layers["commercial_zones"]), 6)
        self.assertEqual(len(self.layers["store_catchments"]), 78)
        self.assertGreater(len(self.layers["catchment_overlap"]), 0)
        self.assertIn("geometry", self.layers["catchment_overlap"].columns)
        self.assertIn("assessment_note", self.layers["cannibalization_risk"].columns)

    def test_kepler_config_contains_all_layers_and_tooltips(self):
        cfg = build_kepler_config(hexagon_radius_km=0.35)
        vis_layers = cfg["config"]["visState"]["layers"]
        self.assertEqual(len(vis_layers), 7)

        data_ids = {l["config"]["dataId"] for l in vis_layers}
        self.assertEqual(
            data_ids,
            {
                "retail_stores",
                "gps_mobility_heatmap",
                "footfall_hexagons",
                "commercial_zones",
                "store_catchments",
                "catchment_overlap",
                "cannibalization_risk",
            },
        )
        for data_id in data_ids:
            self.assertIn(data_id, TOOLTIP_FIELDS)
            self.assertGreater(len(TOOLTIP_FIELDS[data_id]), 0)

        hex_layer = [l for l in vis_layers if l["id"] == "layer_footfall_hexagons"][0]
        self.assertEqual(hex_layer["config"]["visConfig"]["worldUnitSize"], 0.35)

    def test_kepler_html_rendering(self):
        try:
            import keplergl  # noqa: F401
        except ImportError:
            self.skipTest("keplergl not yet installed in environment")

        html_str = render_kepler_html(self.bundle, height=500)
        self.assertIsInstance(html_str, str)
        self.assertGreater(len(html_str), 5000)
        self.assertIn("kepler", html_str.lower())


if __name__ == "__main__":
    unittest.main()
