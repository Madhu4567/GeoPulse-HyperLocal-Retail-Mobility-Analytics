"""
GeoPulse Distance-Based Catchment Analyzer
Categorizes visitor travel distance from user origin anchors to retail stores
into configurable catchment rings (Primary: 0-1km, Secondary: 1-3km, Tertiary: 3-5km, Extended: >5km).
"""
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
import pandas as pd
import numpy as np

import sys
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.settings import PATHS
from data_engineering.spatial.haversine import haversine_vectorized


# Standard distance band thresholds (in kilometers)
DEFAULT_DISTANCE_BANDS = [
    {"band": "Primary Catchment (0-1 km)", "min_km": 0.0, "max_km": 1.0, "order": 1},
    {"band": "Secondary Catchment (1-3 km)", "min_km": 1.0, "max_km": 3.0, "order": 2},
    {"band": "Tertiary Catchment (3-5 km)", "min_km": 3.0, "max_km": 5.0, "order": 3},
    {"band": "Extended Catchment (> 5 km)", "min_km": 5.0, "max_km": 999.0, "order": 4},
]


def derive_user_origin_anchors(gps_df: pd.DataFrame) -> pd.DataFrame:
    """Derive representative origin anchor coordinates for each anonymized user.
    Uses median geographic coordinate of user observations across the study area.
    """
    anchors = gps_df.groupby("user_id")[["latitude", "longitude"]].median().reset_index()
    anchors.rename(columns={"latitude": "origin_lat", "longitude": "origin_lon"}, inplace=True)
    return anchors


class DistanceCatchmentAnalyzer:
    """Evaluates customer travel distances and catchment band distributions for retail stores."""

    def __init__(self, distance_bands: Optional[List[Dict[str, Any]]] = None):
        self.distance_bands = distance_bands or DEFAULT_DISTANCE_BANDS

    def _assign_distance_band(self, distance_km: float) -> str:
        """Assign distance in km to corresponding catchment tier."""
        for b in self.distance_bands:
            if b["min_km"] <= distance_km < b["max_km"]:
                return b["band"]
        return "Extended Catchment (> 5 km)"

    def analyze(
        self,
        visits_df: pd.DataFrame,
        stores_df: pd.DataFrame,
        gps_df: pd.DataFrame,
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Perform distance-based catchment analysis.
        Returns (band_summary_df, visit_level_distances_df).
        """
        # 1. Derive user origin anchors
        user_origins = derive_user_origin_anchors(gps_df)

        # 2. Join visits with user origin coordinates and store coordinates
        active_stores = stores_df[stores_df["store_status"] == "active"][["store_id", "store_name", "store_category", "latitude", "longitude"]].copy()
        active_stores.rename(columns={"latitude": "store_lat", "longitude": "store_lon"}, inplace=True)

        v_merged = visits_df.merge(user_origins, on="user_id", how="inner")
        v_merged = v_merged.merge(active_stores, on="store_id", how="inner")

        # 3. Calculate origin-to-store travel distance
        origin_lats = v_merged["origin_lat"].to_numpy(dtype=np.float64)
        origin_lons = v_merged["origin_lon"].to_numpy(dtype=np.float64)
        store_lats = v_merged["store_lat"].to_numpy(dtype=np.float64)
        store_lons = v_merged["store_lon"].to_numpy(dtype=np.float64)

        travel_distances = haversine_vectorized(origin_lats, origin_lons, store_lats, store_lons)
        v_merged["travel_distance_km"] = np.round(travel_distances, 3)
        v_merged["distance_band"] = v_merged["travel_distance_km"].apply(self._assign_distance_band)

        # 4. Aggregate by store and distance band
        # Store totals for percentage calculation
        store_totals = v_merged.groupby("store_id").agg(
            store_total_visits=("visit_id", "count"),
            store_total_visitors=("user_id", "nunique"),
        ).reset_index()

        band_agg = v_merged.groupby(["store_id", "store_name", "store_category", "distance_band"]).agg(
            total_visits=("visit_id", "count"),
            unique_visitors=("user_id", "nunique"),
            average_distance_km=("travel_distance_km", "mean"),
            median_distance_km=("travel_distance_km", "median"),
        ).reset_index()

        band_agg = band_agg.merge(store_totals, on="store_id", how="left")
        band_agg["visit_percentage"] = np.round((band_agg["total_visits"] / band_agg["store_total_visits"]) * 100.0, 2)
        band_agg["visitor_percentage"] = np.round((band_agg["unique_visitors"] / band_agg["store_total_visitors"]) * 100.0, 2)
        band_agg["average_distance_km"] = np.round(band_agg["average_distance_km"], 2)
        band_agg["median_distance_km"] = np.round(band_agg["median_distance_km"], 2)

        # Order bands logically
        band_order_map = {b["band"]: b["order"] for b in self.distance_bands}
        band_agg["band_order"] = band_agg["distance_band"].map(band_order_map)
        band_agg = band_agg.sort_values(by=["store_id", "band_order"]).reset_index(drop=True)

        result_df = band_agg[[
            "store_id",
            "store_name",
            "store_category",
            "distance_band",
            "unique_visitors",
            "total_visits",
            "average_distance_km",
            "median_distance_km",
            "visitor_percentage",
            "visit_percentage",
        ]]

        return result_df, v_merged

    def save(self, df: pd.DataFrame, output_path: Optional[Path] = None) -> Path:
        out_p = output_path or (PATHS["data_processed"] / "distance_based_catchment.csv")
        out_p.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out_p, index=False)
        return out_p


def analyze_distance_catchment(
    visits_path: Optional[Path] = None,
    stores_path: Optional[Path] = None,
    gps_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    v_p = visits_path or (PATHS["data_processed"] / "detected_store_visits.csv")
    s_p = stores_path or (PATHS["data_processed"] / "cleaned_store_locations.csv")
    g_p = gps_path or (PATHS["data_processed"] / "cleaned_gps_mobility.csv")

    visits_df = pd.read_csv(v_p)
    stores_df = pd.read_csv(s_p)
    gps_df = pd.read_csv(g_p)

    analyzer = DistanceCatchmentAnalyzer()
    band_df, detailed_df = analyzer.analyze(visits_df, stores_df, gps_df)
    saved_p = analyzer.save(band_df, output_path)

    print(f"[DistanceCatchmentAnalyzer] Generated {len(band_df)} catchment band slices across {band_df['store_id'].nunique()} stores.")
    print(f"  Saved to: {saved_p}")
    return band_df, detailed_df


if __name__ == "__main__":
    analyze_distance_catchment()
