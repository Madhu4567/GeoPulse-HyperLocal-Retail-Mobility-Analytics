"""
GeoPulse Visitor-Origin-Based Catchment Analyzer
Analyzes the geographic origin distribution of store patrons, associating customer anchors
with commercial zones and sectors to identify primary geographic demand funnels.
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
from analytics.commercial_zoning.zone_validator import point_in_polygon
from analytics.commercial_zoning.zone_generator import ZONE_DEFINITIONS
from analytics.catchment_analysis.distance_catchment import derive_user_origin_anchors
from data_engineering.spatial.haversine import haversine_vectorized


class VisitorOriginAnalyzer:
    """Maps visitor origin coordinates to geographic zones to measure customer origin concentration."""

    def __init__(self, zone_definitions: Optional[List[Dict[str, Any]]] = None):
        self.zone_definitions = zone_definitions or ZONE_DEFINITIONS

    def _tag_origin_zone(self, lat: float, lon: float) -> Tuple[str, str]:
        """Tag a coordinate with its containing commercial zone or designate non-commercial study sector."""
        for z in self.zone_definitions:
            if point_in_polygon(lat, lon, z["coordinates"]):
                return z["zone_id"], z["zone_name"]

        # If outside commercial zone, categorize by Manhattan geographic tier
        if lat >= 40.78:
            return "RES_UPPER", "Upper Manhattan Residential Sector"
        elif lat >= 40.74:
            return "RES_MID", "Midtown Peripheral Residential Sector"
        elif lat >= 40.71:
            return "RES_LOWER", "Lower Manhattan Residential Sector"
        else:
            return "RES_SOUTH", "South Manhattan / Harbor Sector"

    def analyze(
        self,
        visits_df: pd.DataFrame,
        stores_df: pd.DataFrame,
        gps_df: pd.DataFrame,
    ) -> pd.DataFrame:
        """Perform origin-based catchment distribution analysis."""
        user_origins = derive_user_origin_anchors(gps_df)

        # Tag each user origin with origin zone
        origin_tags = []
        for _, row in user_origins.iterrows():
            zid, zname = self._tag_origin_zone(row["origin_lat"], row["origin_lon"])
            origin_tags.append({"user_id": row["user_id"], "origin_zone_id": zid, "origin_zone_name": zname})

        user_origin_tagged = user_origins.merge(pd.DataFrame(origin_tags), on="user_id")

        # Merge with visits and store coordinates
        active_stores = stores_df[stores_df["store_status"] == "active"][["store_id", "store_name", "store_category", "latitude", "longitude"]].copy()
        active_stores.rename(columns={"latitude": "store_lat", "longitude": "store_lon"}, inplace=True)

        v_merged = visits_df.merge(user_origin_tagged, on="user_id", how="inner")
        v_merged = v_merged.merge(active_stores, on="store_id", how="inner")

        # Travel distance in km
        dists = haversine_vectorized(
            v_merged["origin_lat"].to_numpy(dtype=np.float64),
            v_merged["origin_lon"].to_numpy(dtype=np.float64),
            v_merged["store_lat"].to_numpy(dtype=np.float64),
            v_merged["store_lon"].to_numpy(dtype=np.float64),
        )
        v_merged["distance_km"] = np.round(dists, 3)

        # Total unique visitors and visits per store
        store_totals = v_merged.groupby("store_id").agg(
            store_total_visitors=("user_id", "nunique"),
            store_total_visits=("visit_id", "count"),
        ).reset_index()

        origin_agg = v_merged.groupby(["store_id", "store_name", "store_category", "origin_zone_id", "origin_zone_name"]).agg(
            unique_visitors=("user_id", "nunique"),
            total_visits=("visit_id", "count"),
            average_distance_km=("distance_km", "mean"),
        ).reset_index()

        origin_agg = origin_agg.merge(store_totals, on="store_id", how="left")
        origin_agg["visitor_percentage"] = np.round((origin_agg["unique_visitors"] / origin_agg["store_total_visitors"]) * 100.0, 2)
        origin_agg["visit_percentage"] = np.round((origin_agg["total_visits"] / origin_agg["store_total_visits"]) * 100.0, 2)
        origin_agg["average_distance_km"] = np.round(origin_agg["average_distance_km"], 2)

        result_df = origin_agg.sort_values(by=["store_id", "unique_visitors"], ascending=[True, False]).reset_index(drop=True)
        return result_df[[
            "store_id",
            "store_name",
            "store_category",
            "origin_zone_id",
            "origin_zone_name",
            "unique_visitors",
            "total_visits",
            "average_distance_km",
            "visitor_percentage",
            "visit_percentage",
        ]]

    def save(self, df: pd.DataFrame, output_path: Optional[Path] = None) -> Path:
        out_p = output_path or (PATHS["data_processed"] / "visitor_origin_catchment.csv")
        out_p.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out_p, index=False)
        return out_p


def analyze_visitor_origins(
    visits_path: Optional[Path] = None,
    stores_path: Optional[Path] = None,
    gps_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> pd.DataFrame:
    v_p = visits_path or (PATHS["data_processed"] / "detected_store_visits.csv")
    s_p = stores_path or (PATHS["data_processed"] / "cleaned_store_locations.csv")
    g_p = gps_path or (PATHS["data_processed"] / "cleaned_gps_mobility.csv")

    visits_df = pd.read_csv(v_p)
    stores_df = pd.read_csv(s_p)
    gps_df = pd.read_csv(g_p)

    analyzer = VisitorOriginAnalyzer()
    origin_df = analyzer.analyze(visits_df, stores_df, gps_df)
    saved_p = analyzer.save(origin_df, output_path)

    print(f"[VisitorOriginAnalyzer] Generated {len(origin_df)} store-origin relationship rows.")
    print(f"  Saved to: {saved_p}")
    return origin_df


if __name__ == "__main__":
    analyze_visitor_origins()
