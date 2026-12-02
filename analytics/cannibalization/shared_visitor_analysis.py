"""
Shared Visitor Analysis Module
==============================
Computes pairwise co-visitation, shared unique device counts,
shared visitor percentages, and Jaccard similarity between stores.
"""

from pathlib import Path
import pandas as pd
from itertools import combinations

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_PROCESSED_DIR = BASE_DIR / "data" / "processed"


class SharedVisitorAnalyzer:
    """Analyzes customer overlap and co-visitation behavior across store pairs."""

    def __init__(self, visits_path: Path = None, stores_path: Path = None):
        self.visits_path = visits_path or DATA_PROCESSED_DIR / "detected_store_visits.csv"
        self.stores_path = stores_path or DATA_PROCESSED_DIR / "cleaned_store_locations.csv"

    def analyze(self) -> pd.DataFrame:
        visits_df = pd.read_csv(self.visits_path)
        stores_df = pd.read_csv(self.stores_path)

        # Filter to active stores only
        active_ids = set(stores_df[stores_df["store_status"] == "active"]["store_id"])
        visits_df = visits_df[visits_df["store_id"].isin(active_ids)]

        # Unique visitors per store (set of user_ids)
        store_visitors = visits_df.groupby("store_id")["user_id"].unique().to_dict()
        store_visitors = {k: set(v) for k, v in store_visitors.items()}

        # Store metadata mapping
        store_meta = stores_df.set_index("store_id").to_dict(orient="index")

        sorted_store_ids = sorted(active_ids)
        records = []

        for store_a_id, store_b_id in combinations(sorted_store_ids, 2):
            set_a = store_visitors.get(store_a_id, set())
            set_b = store_visitors.get(store_b_id, set())

            count_a = len(set_a)
            count_b = len(set_b)
            intersection = set_a.intersection(set_b)
            union = set_a.union(set_b)

            shared_count = len(intersection)
            jaccard = round(shared_count / len(union), 4) if len(union) > 0 else 0.0

            pct_a = round((shared_count / count_a) * 100.0, 2) if count_a > 0 else 0.0
            pct_b = round((shared_count / count_b) * 100.0, 2) if count_b > 0 else 0.0
            avg_shared_pct = round((pct_a + pct_b) / 2.0, 2)

            meta_a = store_meta.get(store_a_id, {})
            meta_b = store_meta.get(store_b_id, {})

            records.append({
                "store_a_id": store_a_id,
                "store_a_name": meta_a.get("store_name", "Unknown"),
                "store_a_category": meta_a.get("store_category", "Unknown"),
                "store_b_id": store_b_id,
                "store_b_name": meta_b.get("store_name", "Unknown"),
                "store_b_category": meta_b.get("store_category", "Unknown"),
                "store_a_visitors": count_a,
                "store_b_visitors": count_b,
                "shared_visitors": shared_count,
                "shared_visitor_pct_a": pct_a,
                "shared_visitor_pct_b": pct_b,
                "avg_shared_visitor_pct": avg_shared_pct,
                "jaccard_similarity": jaccard,
            })

        result_df = pd.DataFrame(records)
        result_df.sort_values(by=["shared_visitors", "jaccard_similarity"], ascending=[False, False], inplace=True)
        return result_df

    def run(self, output_path: Path = None) -> pd.DataFrame:
        out = output_path or DATA_PROCESSED_DIR / "shared_visitor_analysis.csv"
        df = self.analyze()
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False)
        return df


if __name__ == "__main__":
    analyzer = SharedVisitorAnalyzer()
    df = analyzer.run()
    print(f"[SharedVisitorAnalyzer] Analyzed {len(df)} store pairs.")
    covisit_pairs = (df["shared_visitors"] > 0).sum()
    max_shared = df["shared_visitors"].max()
    print(f"  Pairs with shared visitors: {covisit_pairs} | Max shared visitors: {max_shared}")
