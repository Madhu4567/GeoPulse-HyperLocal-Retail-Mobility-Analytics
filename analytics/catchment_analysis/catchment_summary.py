"""
GeoPulse Store Catchment Summarizer
Consolidates distance-band distributions and dominant visitor origins into a
comprehensive store-level catchment profile (1 row per store).
"""
from pathlib import Path
from typing import Optional, Dict, Any
import pandas as pd
import numpy as np

import sys
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.settings import PATHS
from analytics.catchment_analysis.distance_catchment import analyze_distance_catchment
from analytics.catchment_analysis.visitor_origin_analysis import analyze_visitor_origins


class CatchmentSummarizer:
    """Aggregates distance-based and origin-based analytics into an executive store catchment scorecard."""

    def summarize(
        self,
        detailed_visits_df: pd.DataFrame,
        origin_df: pd.DataFrame,
    ) -> pd.DataFrame:
        """Combine detailed origin distance visits and origin zones into store-level summary."""
        # Dominant origin zone per store (origin zone with most unique visitors)
        dominant_origins = origin_df.sort_values(
            by=["store_id", "unique_visitors"], ascending=[True, False]
        ).groupby("store_id").first().reset_index()

        dom_map = dominant_origins.set_index("store_id")[["origin_zone_id", "origin_zone_name", "visitor_percentage"]].to_dict("index")

        store_rows = []
        for store_id, group in detailed_visits_df.groupby("store_id"):
            store_name = group["store_name"].iloc[0]
            store_category = group["store_category"].iloc[0]

            total_visits = len(group)
            total_visitors = group["user_id"].nunique()

            # Distance band visitor counts (a user is categorized by their origin distance to store)
            user_dist = group.drop_duplicates(subset=["user_id"])[["user_id", "travel_distance_km", "distance_band"]]

            primary_v = int((user_dist["travel_distance_km"] < 1.0).sum())
            secondary_v = int(((user_dist["travel_distance_km"] >= 1.0) & (user_dist["travel_distance_km"] < 3.0)).sum())
            tertiary_v = int(((user_dist["travel_distance_km"] >= 3.0) & (user_dist["travel_distance_km"] <= 5.0)).sum())
            extended_v = int((user_dist["travel_distance_km"] > 5.0).sum())

            p_pct = round((primary_v / total_visitors) * 100.0, 2) if total_visitors else 0.0
            s_pct = round((secondary_v / total_visitors) * 100.0, 2) if total_visitors else 0.0
            t_pct = round((tertiary_v / total_visitors) * 100.0, 2) if total_visitors else 0.0
            e_pct = round((extended_v / total_visitors) * 100.0, 2) if total_visitors else 0.0

            avg_dist = round(float(user_dist["travel_distance_km"].mean()), 2)
            med_dist = round(float(user_dist["travel_distance_km"].median()), 2)

            dom_info = dom_map.get(store_id, {"origin_zone_id": "UNKNOWN", "origin_zone_name": "Unknown", "visitor_percentage": 0.0})

            # Catchment type classification
            if p_pct >= 50.0:
                catchment_type = "Hyper-Local (Walkable)"
            elif (p_pct + s_pct) >= 60.0:
                catchment_type = "District-Level"
            elif (t_pct + e_pct) >= 40.0:
                catchment_type = "Regional Destination"
            else:
                catchment_type = "Multi-Tier Mixed"

            store_rows.append({
                "store_id": store_id,
                "store_name": store_name,
                "store_category": store_category,
                "total_unique_visitors": total_visitors,
                "total_visits": total_visits,
                "primary_catchment_visitors": primary_v,
                "secondary_catchment_visitors": secondary_v,
                "tertiary_catchment_visitors": tertiary_v,
                "extended_catchment_visitors": extended_v,
                "primary_catchment_pct": p_pct,
                "secondary_catchment_pct": s_pct,
                "tertiary_catchment_pct": t_pct,
                "extended_catchment_pct": e_pct,
                "avg_visitor_distance_km": avg_dist,
                "median_visitor_distance_km": med_dist,
                "dominant_origin_zone_id": dom_info["origin_zone_id"],
                "dominant_origin_zone_name": dom_info["origin_zone_name"],
                "dominant_origin_visitor_pct": dom_info["visitor_percentage"],
                "catchment_profile_type": catchment_type,
            })

        summary_df = pd.DataFrame(store_rows).sort_values(by="store_id").reset_index(drop=True)
        return summary_df

    def save(self, df: pd.DataFrame, output_path: Optional[Path] = None) -> Path:
        out_p = output_path or (PATHS["data_processed"] / "store_catchment_summary.csv")
        out_p.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out_p, index=False)
        return out_p


def summarize_store_catchments(
    band_path: Optional[Path] = None,
    origin_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> pd.DataFrame:
    _, detailed_visits_df = analyze_distance_catchment()
    origin_df = analyze_visitor_origins()

    summarizer = CatchmentSummarizer()
    summary_df = summarizer.summarize(detailed_visits_df, origin_df)
    saved_p = summarizer.save(summary_df, output_path)

    print(f"[CatchmentSummarizer] Generated catchment summaries for {len(summary_df)} stores.")
    print(f"  Saved to: {saved_p}")
    return summary_df


if __name__ == "__main__":
    summarize_store_catchments()
