"""
Section 5: Cannibalization Risk Analysis Page
=============================================
Displays mobility-based cannibalization risk overview, factor scoring explanation,
shared visitor vs. overlap scatter, store-pair rankings, and interactive Kepler.gl map.
"""

import streamlit as st

from dashboard.data.data_loader import DashboardDataBundle
from dashboard.components.charts import (
    chart_cannibalization_risk_distribution,
    chart_top_cannibalization_pairs,
    chart_overlap_vs_shared_visitors,
)
from dashboard.maps.map_generator import render_kepler_html, embed_kepler_html


def render(bundle: DashboardDataBundle) -> None:
    st.subheader("Cannibalization Risk & Competitive Overlap Analysis")
    st.warning(
        "**Analytical Interpretation Notice:** Metrics below represent a **mobility-based potential cannibalization "
        "risk assessment** derived from geographic overlap, co-visitation, proximity, and category matching. "
        "Spatial overlap alone does not prove actual sales loss."
    )

    if bundle.cannibalization_scores.empty:
        st.info("No store pairs match the current global filters.")
        return

    tier_counts = bundle.cannibalization_scores["risk_tier"].value_counts().to_dict()
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Evaluated Store Pairs", len(bundle.cannibalization_scores))
    with c2:
        st.metric("High Risk (>= 60)", tier_counts.get("High Risk", 0))
    with c3:
        st.metric("Medium Risk (30-59.9)", tier_counts.get("Medium Risk", 0))
    with c4:
        st.metric("Low Risk (< 30)", tier_counts.get("Low Risk", 0))

    with st.expander("How the Composite Cannibalization Risk Score (0–100) is Calculated", expanded=False):
        st.markdown(
            """
            Each store pair ($A < B$) is scored using five weighted mobility and spatial indicators:
            - **Geographic Catchment Overlap (30%)**: Mean overlap % of 3 km geodesic trade areas.
            - **Shared Visitor Rate (30%)**: Mean share of unique patrons co-visiting both stores.
            - **Spatial Proximity (15%)**: Distance decay $100 \\times \\max(0, 1 - d / 3.0\\text{ km})$.
            - **Jaccard Co-Visitation Similarity (15%)**: $|U_A \\cap U_B| / |U_A \\cup U_B| \\times 100$.
            - **Commercial Zone Co-location (10%)**: Bonus when both stores operate inside the same commercial zone.

            The base composite score is then adjusted by a **Category / Brand Multiplier**:
            - **Same Brand ($1.20\\times$)**: Direct internal brand cannibalization.
            - **Same Category, Different Brand ($1.00\\times$)**: Direct competitive substitution.
            - **Cross-Category ($0.40\\times$)**: Footfall synergy / cross-shopping agglomeration.
            """
        )

    col1, col2 = st.columns([2, 3])
    with col1:
        st.plotly_chart(chart_cannibalization_risk_distribution(bundle.cannibalization_scores), width="stretch")
    with col2:
        st.plotly_chart(chart_overlap_vs_shared_visitors(bundle.cannibalization_scores), width="stretch")

    st.plotly_chart(chart_top_cannibalization_pairs(bundle.cannibalization_scores, top_n=12), width="stretch")

    st.markdown("### Cannibalization Risk Network Map (Kepler.gl)")
    try:
        html_str = render_kepler_html(
            bundle=bundle,
            visible_layers={
                "retail_stores": True,
                "cannibalization_risk": True,
                "catchment_overlap": True,
                "commercial_zones": True,
                "gps_mobility_heatmap": False,
                "footfall_hexagons": False,
                "store_catchments": False,
            },
            height=540,
            include_layer_keys=["retail_stores", "cannibalization_risk", "catchment_overlap", "commercial_zones"],
        )
        if html_str:
            embed_kepler_html(html_str, height=560)
    except Exception as exc:
        st.error(f"Unable to render cannibalization map: {exc}")

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.markdown("#### Highest Risk Store Pairs")
        st.dataframe(
            bundle.cannibalization_scores[[
                "store_a_name", "store_b_name", "distance_km", "overlap_score",
                "shared_visitors", "jaccard_similarity", "cannibalization_risk_score", "risk_tier", "relationship_type"
            ]].head(20),
            width="stretch",
            hide_index=True,
        )
    with col_t2:
        st.markdown("#### Store Vulnerability Scorecard")
        if not bundle.store_cannibalization_summary.empty:
            st.dataframe(
                bundle.store_cannibalization_summary[[
                    "store_id", "store_name", "store_category", "high_risk_pair_count",
                    "same_category_high_risk_count", "max_cannibalization_risk_score",
                    "highest_risk_peer_store_name", "overall_store_vulnerability"
                ]],
                width="stretch",
                hide_index=True,
            )
