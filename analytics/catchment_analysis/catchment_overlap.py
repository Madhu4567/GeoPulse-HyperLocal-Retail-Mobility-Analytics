"""
GeoPulse Geographic Catchment Overlap Calculator
Evaluates spatial intersection areas, asymmetric overlap percentages,
and Intersection over Union (IoU) between all eligible retail store pairs.
"""
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
import math
import itertools
import pandas as pd
import numpy as np

import sys
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.settings import PATHS
from data_engineering.spatial.haversine import haversine_distance


def calculate_circle_intersection_area(d: float, r1: float, r2: float) -> float:
    """Calculate the exact planar intersection area of two circular disks
    with radii r1 and r2 separated by center-to-center distance d.

    Parameters:
        d: Distance between circle centers.
        r1, r2: Radii of the two circles.

    Returns:
        Intersection surface area in the same metric units squared.
    """
    if d >= r1 + r2:
        return 0.0

    if d <= abs(r1 - r2):
        # Smaller circle is completely contained within the larger
        r_small = min(r1, r2)
        return math.pi * (r_small ** 2)

    # Standard lens intersection formula
    part1 = (r1 ** 2) * math.acos((d ** 2 + r1 ** 2 - r2 ** 2) / (2.0 * d * r1))
    part2 = (r2 ** 2) * math.acos((d ** 2 + r2 ** 2 - r1 ** 2) / (2.0 * d * r2))
    part3 = 0.5 * math.sqrt(
        max(0.0, (-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))
    )

    return part1 + part2 - part3


class CatchmentOverlapCalculator:
    """Calculates pairwise catchment area overlaps, symmetric/asymmetric overlap metrics, and IoU."""

    def __init__(self, catchment_radius_km: float = 3.0):
        self.catchment_radius_km = catchment_radius_km

    def calculate_pairwise_overlaps(self, stores_df: pd.DataFrame) -> pd.DataFrame:
        """Compute catchment overlap metrics between all unique store pairs (A < B)."""
        active_stores = stores_df[stores_df["store_status"] == "active"].sort_values(by="store_id").reset_index(drop=True)

        r = self.catchment_radius_km
        area_circle = math.pi * (r ** 2)

        pairs = []
        for i, s_a in active_stores.iterrows():
            for j, s_b in active_stores.iterrows():
                if i >= j:
                    continue  # Ensure unique store_a < store_b pairing

                dist_km = haversine_distance(
                    float(s_a["latitude"]), float(s_a["longitude"]),
                    float(s_b["latitude"]), float(s_b["longitude"])
                )

                inter_area = calculate_circle_intersection_area(dist_km, r, r)
                union_area = (2.0 * area_circle) - inter_area
                iou = round(inter_area / union_area, 4) if union_area > 0 else 0.0

                overlap_pct_a = round((inter_area / area_circle) * 100.0, 2)
                overlap_pct_b = round((inter_area / area_circle) * 100.0, 2)

                # Overlap category
                if overlap_pct_a >= 50.0:
                    cat = "High Overlap (> 50%)"
                elif overlap_pct_a >= 20.0:
                    cat = "Moderate Overlap (20-50%)"
                elif overlap_pct_a > 0.0:
                    cat = "Low Overlap (< 20%)"
                else:
                    cat = "No Overlap (0%)"

                same_category = s_a["store_category"] == s_b["store_category"]

                pairs.append({
                    "store_a_id": s_a["store_id"],
                    "store_a_name": s_a["store_name"],
                    "store_a_category": s_a["store_category"],
                    "store_b_id": s_b["store_id"],
                    "store_b_name": s_b["store_name"],
                    "store_b_category": s_b["store_category"],
                    "is_same_category": same_category,
                    "distance_between_stores_km": round(dist_km, 3),
                    "catchment_radius_km": r,
                    "store_a_area_sq_km": round(area_circle, 2),
                    "store_b_area_sq_km": round(area_circle, 2),
                    "intersection_area_sq_km": round(inter_area, 2),
                    "store_a_overlap_percentage": overlap_pct_a,
                    "store_b_overlap_percentage": overlap_pct_b,
                    "intersection_over_union": iou,
                    "overlap_category": cat,
                })

        overlap_df = pd.DataFrame(pairs)
        overlap_df = overlap_df.sort_values(by="distance_between_stores_km").reset_index(drop=True)
        return overlap_df

    def save(self, df: pd.DataFrame, output_path: Optional[Path] = None) -> Path:
        out_p = output_path or (PATHS["data_processed"] / "catchment_overlap.csv")
        out_p.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out_p, index=False)
        return out_p


def calculate_catchment_overlap(
    stores_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
    catchment_radius_km: float = 3.0,
) -> pd.DataFrame:
    s_p = stores_path or (PATHS["data_processed"] / "cleaned_store_locations.csv")
    stores_df = pd.read_csv(s_p)

    calculator = CatchmentOverlapCalculator(catchment_radius_km=catchment_radius_km)
    overlap_df = calculator.calculate_pairwise_overlaps(stores_df)
    saved_p = calculator.save(overlap_df, output_path)

    print(f"[CatchmentOverlapCalculator] Calculated overlaps for {len(overlap_df)} store pairs.")
    high_count = (overlap_df["overlap_category"] == "High Overlap (> 50%)").sum()
    print(f"  Pairs with High Overlap (>50%): {high_count}")
    print(f"  Saved to: {saved_p}")
    return overlap_df


if __name__ == "__main__":
    calculate_catchment_overlap()
