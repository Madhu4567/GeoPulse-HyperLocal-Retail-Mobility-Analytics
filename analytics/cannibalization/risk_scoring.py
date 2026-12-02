"""
Cannibalization Risk Scoring Module
===================================
Computes composite cannibalization risk scores (0-100) using multi-factor indicators:
- Geographic Catchment Overlap (Weight: 30%)
- Shared Visitor Percentage (Weight: 30%)
- Spatial Proximity (Weight: 15%)
- Jaccard Co-visitation Similarity (Weight: 15%)
- Commercial Zone Co-location (Weight: 10%)

Direct retail cannibalization occurs primarily when stores compete in the same
category or brand; cross-category pairs represent footfall synergy / cross-shopping.
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
DATA_PROCESSED_DIR = BASE_DIR / "data" / "processed"


class CannibalizationRiskScorer:
    """Calculates multi-indicator cannibalization risk score and classifies risk tiers."""

    def __init__(
        self,
        pairs_path: Path = None,
        overlap_path: Path = None,
        shared_visitors_path: Path = None,
    ):
        self.pairs_path = pairs_path
        self.overlap_path = overlap_path or DATA_PROCESSED_DIR / "catchment_overlap.csv"
        self.shared_visitors_path = shared_visitors_path or DATA_PROCESSED_DIR / "shared_visitor_analysis.csv"

    def compute_risk(self) -> pd.DataFrame:
        from analytics.cannibalization.store_pair_generation import StorePairGenerator

        # Load store pair baseline
        generator = StorePairGenerator()
        pairs_df = generator.generate_pairs()

        # Load catchment overlap
        if not self.overlap_path.exists():
            from analytics.catchment_analysis.catchment_overlap import CatchmentOverlapCalculator
            overlap_df = CatchmentOverlapCalculator().run()
        else:
            overlap_df = pd.read_csv(self.overlap_path)

        # Load shared visitors
        if not self.shared_visitors_path.exists():
            from analytics.cannibalization.shared_visitor_analysis import SharedVisitorAnalyzer
            shared_df = SharedVisitorAnalyzer().run()
        else:
            shared_df = pd.read_csv(self.shared_visitors_path)

        # Merge overlap metrics
        overlap_sub = overlap_df[[
            "store_a_id", "store_b_id", "intersection_area_sq_km",
            "store_a_overlap_percentage", "store_b_overlap_percentage", "intersection_over_union"
        ]].copy()
        merged = pairs_df.merge(overlap_sub, on=["store_a_id", "store_b_id"], how="left")

        # Merge shared visitor metrics
        shared_sub = shared_df[[
            "store_a_id", "store_b_id", "store_a_visitors", "store_b_visitors",
            "shared_visitors", "shared_visitor_pct_a", "shared_visitor_pct_b",
            "avg_shared_visitor_pct", "jaccard_similarity"
        ]].copy()
        merged = merged.merge(shared_sub, on=["store_a_id", "store_b_id"], how="left")

        # Fill NaNs with defaults
        merged["intersection_over_union"] = merged["intersection_over_union"].fillna(0.0)
        merged["store_a_overlap_percentage"] = merged["store_a_overlap_percentage"].fillna(0.0)
        merged["store_b_overlap_percentage"] = merged["store_b_overlap_percentage"].fillna(0.0)
        merged["avg_shared_visitor_pct"] = merged["avg_shared_visitor_pct"].fillna(0.0)
        merged["jaccard_similarity"] = merged["jaccard_similarity"].fillna(0.0)
        merged["shared_visitors"] = merged["shared_visitors"].fillna(0).astype(int)

        # Component 1: Catchment Overlap Score (0 - 100)
        # Average percentage overlap of the two store 3km buffers
        merged["overlap_score"] = (
            (merged["store_a_overlap_percentage"] + merged["store_b_overlap_percentage"]) / 2.0
        ).clip(0.0, 100.0)

        # Component 2: Shared Visitor Score (0 - 100)
        # Average proportion of visitors shared between stores
        merged["shared_visitor_score"] = merged["avg_shared_visitor_pct"].clip(0.0, 100.0)

        # Component 3: Spatial Proximity Score (0 - 100)
        # Stores within 0 km have 100 score; stores >= 3 km have 0 score.
        merged["proximity_score"] = (
            100.0 * (1.0 - (merged["distance_km"] / 3.0).clip(0.0, 1.0))
        ).round(2)

        # Component 4: Co-visitation Similarity Score (0 - 100)
        # Scaled Jaccard similarity (0.0 - 1.0 -> 0 - 100)
        merged["jaccard_score"] = (merged["jaccard_similarity"] * 100.0).clip(0.0, 100.0).round(2)

        # Component 5: Commercial Zone Co-location Score (0 or 100)
        merged["zone_score"] = np.where(merged["is_same_commercial_zone"], 100.0, 0.0)

        # Base Multi-Indicator Score (Weights: 30%, 30%, 15%, 15%, 10%)
        merged["composite_base_score"] = (
            0.30 * merged["overlap_score"] +
            0.30 * merged["shared_visitor_score"] +
            0.15 * merged["proximity_score"] +
            0.15 * merged["jaccard_score"] +
            0.10 * merged["zone_score"]
        ).round(2)

        # Categorical Cannibalization Factor:
        # Same Category + Same Brand: Direct cannibalization (Multiplier 1.2, capped at 100)
        # Same Category + Different Brand: Direct competitor cannibalization (Multiplier 1.0)
        # Different Category: Cross-shopping / Footfall synergy (Multiplier 0.40)
        def get_category_multiplier(row):
            if row["is_same_brand"]:
                return 1.20
            elif row["is_same_category"]:
                return 1.00
            else:
                return 0.40

        merged["category_multiplier"] = merged.apply(get_category_multiplier, axis=1)
        merged["cannibalization_risk_score"] = (
            (merged["composite_base_score"] * merged["category_multiplier"]).clip(0.0, 100.0)
        ).round(2)

        # Risk Classification Tier
        def classify_risk(score):
            if score >= 60.0:
                return "High Risk"
            elif score >= 30.0:
                return "Medium Risk"
            else:
                return "Low Risk"

        merged["risk_tier"] = merged["cannibalization_risk_score"].apply(classify_risk)

        # Business Impact Relationship
        def get_relationship_type(row):
            if row["risk_tier"] == "High Risk":
                if row["is_same_brand"]:
                    return "Internal Brand Cannibalization"
                elif row["is_same_category"]:
                    return "Intense Direct Category Competition"
                else:
                    return "High Cross-Category Footfall Competition"
            elif row["risk_tier"] == "Medium Risk":
                if row["is_same_category"]:
                    return "Moderate Category Competition"
                else:
                    return "Commercial Zone Co-visitation Synergy"
            else:
                if row["is_same_category"]:
                    return "Distant Category Competitor"
                else:
                    return "Complementary / Independent"

        merged["relationship_type"] = merged.apply(get_relationship_type, axis=1)

        merged.sort_values(by="cannibalization_risk_score", ascending=False, inplace=True)
        return merged

    def run(self, output_path: Path = None) -> pd.DataFrame:
        out = output_path or DATA_PROCESSED_DIR / "cannibalization_risk_scores.csv"
        df = self.compute_risk()
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False)
        return df


if __name__ == "__main__":
    scorer = CannibalizationRiskScorer()
    df = scorer.run()
    print(f"[CannibalizationRiskScorer] Scored {len(df)} store pairs.")
    print("Risk Tier Distribution:")
    print(df["risk_tier"].value_counts())
    print("\nTop 5 Highest Cannibalization Risk Pairs:")
    top_cols = [
        "store_a_name", "store_b_name", "is_same_category", "distance_km",
        "overlap_score", "shared_visitors", "cannibalization_risk_score", "relationship_type"
    ]
    print(df[top_cols].head())
