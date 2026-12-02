"""
Store-Level Cannibalization Risk Summary Module
===============================================
Aggregates pairwise cannibalization risk scores to produce a single store-level
risk profile for each active retail store.
"""

import sys
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
DATA_PROCESSED_DIR = BASE_DIR / "data" / "processed"


class StoreRiskSummarizer:
    """Summarizes cannibalization risk at the individual store level."""

    def __init__(
        self,
        risk_scores_path: Path = None,
        stores_path: Path = None,
    ):
        self.risk_scores_path = risk_scores_path or DATA_PROCESSED_DIR / "cannibalization_risk_scores.csv"
        self.stores_path = stores_path or DATA_PROCESSED_DIR / "cleaned_store_locations.csv"

    def summarize(self) -> pd.DataFrame:
        scores_df = pd.read_csv(self.risk_scores_path)
        stores_df = pd.read_csv(self.stores_path)

        active_stores = stores_df[stores_df["store_status"] == "active"].copy()
        summaries = []

        for _, store in active_stores.iterrows():
            s_id = store["store_id"]
            s_name = store["store_name"]
            s_cat = store["store_category"]

            # Filter pairs where this store is store_a or store_b
            pairs_as_a = scores_df[scores_df["store_a_id"] == s_id].copy()
            pairs_as_b = scores_df[scores_df["store_b_id"] == s_id].copy()

            # Align peer store info
            pairs_as_a["peer_id"] = pairs_as_a["store_b_id"]
            pairs_as_a["peer_name"] = pairs_as_a["store_b_name"]
            pairs_as_a["peer_cat"] = pairs_as_a["store_b_category"]
            pairs_as_a["my_shared_pct"] = pairs_as_a["shared_visitor_pct_a"]

            pairs_as_b["peer_id"] = pairs_as_b["store_a_id"]
            pairs_as_b["peer_name"] = pairs_as_b["store_a_name"]
            pairs_as_b["peer_cat"] = pairs_as_b["store_a_category"]
            pairs_as_b["my_shared_pct"] = pairs_as_b["shared_visitor_pct_b"]

            all_store_pairs = pd.concat([pairs_as_a, pairs_as_b], ignore_index=True)

            high_risk_count = (all_store_pairs["risk_tier"] == "High Risk").sum()
            med_risk_count = (all_store_pairs["risk_tier"] == "Medium Risk").sum()
            low_risk_count = (all_store_pairs["risk_tier"] == "Low Risk").sum()

            same_cat_high_risk_count = (
                (all_store_pairs["risk_tier"] == "High Risk") &
                (all_store_pairs["is_same_category"] == True)
            ).sum()

            max_risk_row = all_store_pairs.loc[all_store_pairs["cannibalization_risk_score"].idxmax()] if not all_store_pairs.empty else None

            max_risk_score = max_risk_row["cannibalization_risk_score"] if max_risk_row is not None else 0.0
            highest_risk_peer_id = max_risk_row["peer_id"] if max_risk_row is not None else "N/A"
            highest_risk_peer_name = max_risk_row["peer_name"] if max_risk_row is not None else "N/A"
            highest_risk_distance_km = max_risk_row["distance_km"] if max_risk_row is not None else 0.0

            avg_score = round(all_store_pairs["cannibalization_risk_score"].mean(), 2) if not all_store_pairs.empty else 0.0
            avg_shared_pct = round(all_store_pairs["my_shared_pct"].mean(), 2) if not all_store_pairs.empty else 0.0

            # Store overall vulnerability level
            if max_risk_score >= 60.0 or same_cat_high_risk_count >= 1:
                store_vulnerability = "High Vulnerability"
            elif max_risk_score >= 30.0 or med_risk_count >= 3:
                store_vulnerability = "Moderate Vulnerability"
            else:
                store_vulnerability = "Low Vulnerability"

            summaries.append({
                "store_id": s_id,
                "store_name": s_name,
                "store_category": s_cat,
                "total_evaluated_peers": len(all_store_pairs),
                "high_risk_pair_count": int(high_risk_count),
                "same_category_high_risk_count": int(same_cat_high_risk_count),
                "medium_risk_pair_count": int(med_risk_count),
                "low_risk_pair_count": int(low_risk_count),
                "max_cannibalization_risk_score": float(max_risk_score),
                "highest_risk_peer_store_id": highest_risk_peer_id,
                "highest_risk_peer_store_name": highest_risk_peer_name,
                "distance_to_highest_risk_peer_km": float(highest_risk_distance_km),
                "average_peer_risk_score": float(avg_score),
                "average_shared_visitor_pct": float(avg_shared_pct),
                "overall_store_vulnerability": store_vulnerability,
            })

        df_summary = pd.DataFrame(summaries)
        df_summary.sort_values(by="max_cannibalization_risk_score", ascending=False, inplace=True)
        return df_summary

    def run(self, output_path: Path = None) -> pd.DataFrame:
        out = output_path or DATA_PROCESSED_DIR / "store_cannibalization_summary.csv"
        df = self.summarize()
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False)
        return df


if __name__ == "__main__":
    summarizer = StoreRiskSummarizer()
    df = summarizer.run()
    print(f"[StoreRiskSummarizer] Generated store risk summary for {len(df)} stores.")
    print("\nOverall Store Vulnerability Distribution:")
    print(df["overall_store_vulnerability"].value_counts())
    print("\nTop 5 Most Vulnerable Stores:")
    cols = [
        "store_id", "store_name", "store_category", "max_cannibalization_risk_score",
        "highest_risk_peer_store_name", "same_category_high_risk_count", "overall_store_vulnerability"
    ]
    print(df[cols].head())
