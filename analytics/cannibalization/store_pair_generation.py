"""
Store Pair Generation Module
============================
Generates unique, non-reflexive pairs of stores (A < B) with metadata,
spatial distance, commercial zone mapping, and category/brand comparability flags.
"""

from pathlib import Path
from itertools import combinations
import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_PROCESSED_DIR = BASE_DIR / "data" / "processed"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculates great-circle distance in kilometers using the Haversine formula."""
    r = 6371.0088
    phi1, phi2 = radians(lat1), radians(lat2)
    delta_phi = radians(lat2 - lat1)
    delta_lambda = radians(lon2 - lon1)
    a = sin(delta_phi / 2.0) ** 2 + cos(phi1) * cos(phi2) * sin(delta_lambda / 2.0) ** 2
    c = 2.0 * asin(sqrt(min(1.0, max(0.0, a))))
    return round(r * c, 3)


def extract_brand_prefix(store_name: str) -> str:
    """Extracts base brand name before hyphen/location suffix."""
    if not isinstance(store_name, str):
        return ""
    return store_name.split(" - ")[0].strip()


class StorePairGenerator:
    """Generates unique combinations of store pairs with spatial and categorical attributes."""

    def __init__(self, stores_path: Path = None, store_zone_path: Path = None):
        self.stores_path = stores_path or DATA_PROCESSED_DIR / "cleaned_store_locations.csv"
        self.store_zone_path = store_zone_path or DATA_PROCESSED_DIR / "store_zone_mapping.csv"

    def generate_pairs(self) -> pd.DataFrame:
        stores_df = pd.read_csv(self.stores_path)
        active_stores = stores_df[stores_df["store_status"] == "active"].copy()

        # Merge zone mapping if available
        if self.store_zone_path.exists():
            zone_df = pd.read_csv(self.store_zone_path)
            if "zone_id" in zone_df.columns:
                active_stores = active_stores.merge(
                    zone_df[["store_id", "zone_id", "zone_name"]],
                    on="store_id",
                    how="left"
                )
        if "zone_id" not in active_stores.columns:
            active_stores["zone_id"] = "UNKNOWN"
            active_stores["zone_name"] = "Unknown Zone"

        active_stores["brand_name"] = active_stores["store_name"].apply(extract_brand_prefix)

        pairs_list = []
        store_records = active_stores.to_dict(orient="records")

        # Sort by store_id for deterministic order
        store_records = sorted(store_records, key=lambda s: s["store_id"])

        for store_a, store_b in combinations(store_records, 2):
            dist_km = haversine_km(
                store_a["latitude"], store_a["longitude"],
                store_b["latitude"], store_b["longitude"]
            )
            is_same_cat = bool(store_a["store_category"] == store_b["store_category"])
            is_same_brand = bool(store_a["brand_name"] == store_b["brand_name"])
            is_same_zone = bool(
                store_a.get("zone_id") != "UNKNOWN" and
                store_a.get("zone_id") == store_b.get("zone_id")
            )

            pairs_list.append({
                "store_a_id": store_a["store_id"],
                "store_a_name": store_a["store_name"],
                "store_a_category": store_a["store_category"],
                "store_a_brand": store_a["brand_name"],
                "store_a_zone_id": store_a.get("zone_id", "UNKNOWN"),
                "store_b_id": store_b["store_id"],
                "store_b_name": store_b["store_name"],
                "store_b_category": store_b["store_category"],
                "store_b_brand": store_b["brand_name"],
                "store_b_zone_id": store_b.get("zone_id", "UNKNOWN"),
                "distance_km": dist_km,
                "is_same_category": is_same_cat,
                "is_same_brand": is_same_brand,
                "is_same_commercial_zone": is_same_zone,
            })

        return pd.DataFrame(pairs_list)


if __name__ == "__main__":
    generator = StorePairGenerator()
    df_pairs = generator.generate_pairs()
    print(f"[StorePairGenerator] Generated {len(df_pairs)} unique store pairs.")
    same_cat_count = df_pairs["is_same_category"].sum()
    same_brand_count = df_pairs["is_same_brand"].sum()
    print(f"  Same-Category Pairs: {same_cat_count} | Same-Brand Pairs: {same_brand_count}")
