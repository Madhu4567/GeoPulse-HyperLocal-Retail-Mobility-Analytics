"""
GeoPulse Store Catchment Geometry Generator
Generates geodesic polygon buffers (Primary: 1km, Secondary: 3km, Tertiary: 5km)
around retail stores on WGS84 ellipsoid without planar degree distortion.
"""
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
import math
import json
import pandas as pd
import numpy as np

import sys
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.settings import PATHS
from analytics.commercial_zoning.zone_validator import geodesic_polygon_area_sq_km

# Mean Earth radius in kilometers
EARTH_RADIUS_KM = 6371.0088


def geodesic_circle_polygon(
    center_lat: float,
    center_lon: float,
    radius_km: float,
    num_points: int = 36,
) -> List[Tuple[float, float]]:
    """Compute (lat, lon) coordinates of a circular geodesic buffer on Earth surface.

    Parameters:
        center_lat, center_lon: Center coordinates in decimal degrees.
        radius_km: Radius of circle in kilometers.
        num_points: Number of vertices along the circumference.

    Returns:
        List of (latitude, longitude) vertices forming a closed ring.
    """
    coords = []
    lat0_rad = math.radians(center_lat)
    lon0_rad = math.radians(center_lon)
    angular_dist = radius_km / EARTH_RADIUS_KM

    for i in range(num_points + 1):
        bearing = (2.0 * math.pi * i) / num_points

        sin_lat = math.sin(lat0_rad) * math.cos(angular_dist) + math.cos(lat0_rad) * math.sin(angular_dist) * math.cos(bearing)
        lat_rad = math.asin(sin_lat)

        y = math.sin(bearing) * math.sin(angular_dist) * math.cos(lat0_rad)
        x = math.cos(angular_dist) - math.sin(lat0_rad) * math.sin(lat_rad)
        lon_rad = lon0_rad + math.atan2(y, x)

        lat_deg = math.degrees(lat_rad)
        lon_deg = math.degrees(lon_rad)
        coords.append((round(lat_deg, 6), round(lon_deg, 6)))

    return coords


def coords_to_wkt(coords: List[Tuple[float, float]]) -> str:
    """Format (lat, lon) list into WKT POLYGON((lon lat, ...))."""
    pts = [f"{lon:.6f} {lat:.6f}" for lat, lon in coords]
    return f"POLYGON(({', '.join(pts)}))"


class CatchmentGeometryGenerator:
    """Generates standard multi-tier catchment geometry polygons for stores."""

    def __init__(self, tiers: Optional[Dict[str, float]] = None):
        self.tiers = tiers or {
            "primary": 1.0,     # 1 km
            "secondary": 3.0,   # 3 km
            "tertiary": 5.0,    # 5 km
        }

    def generate_geometries(self, stores_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Generate polygon geometry records and GeoJSON feature collection."""
        active_stores = stores_df[stores_df["store_status"] == "active"].copy()

        records = []
        geojson_features = []

        for _, s in active_stores.iterrows():
            sid = s["store_id"]
            sname = s["store_name"]
            scat = s["store_category"]
            lat = float(s["latitude"])
            lon = float(s["longitude"])

            for tier_name, radius_km in self.tiers.items():
                ring_coords = geodesic_circle_polygon(lat, lon, radius_km, num_points=36)
                area_sq_km = geodesic_polygon_area_sq_km(ring_coords)
                wkt_poly = coords_to_wkt(ring_coords)

                # GeoJSON ring: [lon, lat]
                geojson_ring = [[p_lon, p_lat] for p_lat, p_lon in ring_coords]

                records.append({
                    "store_id": sid,
                    "store_name": sname,
                    "store_category": scat,
                    "catchment_tier": tier_name,
                    "radius_km": radius_km,
                    "area_sq_km": area_sq_km,
                    "geometry": wkt_poly,
                })

                geojson_features.append({
                    "type": "Feature",
                    "id": f"{sid}_{tier_name}",
                    "properties": {
                        "store_id": sid,
                        "store_name": sname,
                        "store_category": scat,
                        "catchment_tier": tier_name,
                        "radius_km": radius_km,
                        "area_sq_km": area_sq_km,
                    },
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [geojson_ring],
                    },
                })

        df = pd.DataFrame(records)
        geojson_data = {
            "type": "FeatureCollection",
            "features": geojson_features,
            "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}},
        }

        return df, geojson_data

    def save(
        self,
        df: pd.DataFrame,
        geojson_data: Dict[str, Any],
        output_dir: Optional[Path] = None,
    ) -> Tuple[Path, Path]:
        out_d = output_dir or (PATHS["data_processed"] / "store_catchment_geometries")
        out_d.mkdir(parents=True, exist_ok=True)

        csv_p = out_d / "store_catchment_geometries.csv"
        geo_p = out_d / "store_catchment_geometries.geojson"

        df.to_csv(csv_p, index=False)
        with open(geo_p, "w", encoding="utf-8") as f:
            json.dump(geojson_data, f, indent=2)

        return csv_p, geo_p


def generate_catchment_geometries(
    stores_path: Optional[Path] = None,
    output_dir: Optional[Path] = None,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    s_p = stores_path or (PATHS["data_processed"] / "cleaned_store_locations.csv")
    stores_df = pd.read_csv(s_p)

    generator = CatchmentGeometryGenerator()
    geom_df, geojson_data = generator.generate_geometries(stores_df)
    csv_p, geo_p = generator.save(geom_df, geojson_data, output_dir)

    print(f"[CatchmentGeometryGenerator] Generated {len(geom_df)} catchment polygon rings across {geom_df['store_id'].nunique()} stores.")
    print(f"  Saved to: {csv_p} and {geo_p}")
    return geom_df, geojson_data


if __name__ == "__main__":
    generate_catchment_geometries()
