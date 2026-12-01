"""
Unit Tests for Catchment Geometry Generation
===========================================
"""

import unittest
from pathlib import Path
import json
import pandas as pd
import numpy as np
from math import pi

import sys
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from analytics.catchment_analysis.catchment_geometry import (
    geodesic_circle_polygon,
    CatchmentGeometryGenerator
)


class TestCatchmentGeometry(unittest.TestCase):
    """Tests geodesic polygon generation and GeoJSON output."""

    def test_generate_geodesic_circle_properties(self):
        lat, lon = 40.7580, -73.9855  # Times Square NYC
        radius_km = 1.0
        coords = geodesic_circle_polygon(lat, lon, radius_km, num_points=36)

        # Polygon should have 37 coordinates (closed ring: first == last)
        self.assertEqual(len(coords), 37)
        self.assertEqual(coords[0], coords[-1])

        # Coordinates should be (lat, lon) format
        for pt in coords:
            self.assertEqual(len(pt), 2)
            self.assertTrue(-90.0 <= pt[0] <= 90.0)
            self.assertTrue(-180.0 <= pt[1] <= 180.0)

    def test_geometry_csv_and_geojson_files(self):
        csv_path = BASE_DIR / "data" / "processed" / "store_catchment_geometries" / "store_catchment_geometries.csv"
        geojson_path = BASE_DIR / "data" / "processed" / "store_catchment_geometries" / "store_catchment_geometries.geojson"

        self.assertTrue(csv_path.exists(), "Geometries CSV should exist")
        self.assertTrue(geojson_path.exists(), "Geometries GeoJSON should exist")

        df = pd.read_csv(csv_path)
        # 26 active stores * 3 bands (1km, 3km, 5km) = 78 rings
        self.assertEqual(len(df), 78)
        self.assertIn("radius_km", df.columns)
        self.assertIn("geometry", df.columns)
        self.assertIn("area_sq_km", df.columns)

        # Area of 1km circle is ~3.14 sq km, 3km is ~28.27 sq km
        area_1km = df[df["radius_km"] == 1.0]["area_sq_km"].iloc[0]
        self.assertAlmostEqual(area_1km, pi * 1.0**2, delta=0.1)

        area_3km = df[df["radius_km"] == 3.0]["area_sq_km"].iloc[0]
        self.assertAlmostEqual(area_3km, pi * 3.0**2, delta=0.5)

        with open(geojson_path, "r", encoding="utf-8") as f:
            gj = json.load(f)
        self.assertEqual(gj["type"], "FeatureCollection")
        self.assertEqual(len(gj["features"]), 78)


if __name__ == "__main__":
    unittest.main()
