"""
Section 4: Catchment Analysis Page
==================================
Displays distance band distributions, store catchment profiles, visitor-origin
zone breakdown, catchment overlap metrics, and Kepler.gl catchment & overlap map.
"""

import streamlit as st

from dashboard.data.data_loader import DashboardDataBundle
from dashboard.components.charts import (
    chart_distance_band_distribution,
    chart_catchment_profile_comparison,
    chart_visitor_origin_zones,
)
from dashboard.maps.map_generator import render_kepler_html, embed_kepler_html


def render(bundle: DashboardDataBundle) -> None:
    st.subheader("Store Catchment & Origin Analytics")

    if bundle.catchment_summary.empty:
        st.info("No catchment data matches the current global filters.")
        return

    c1, c2, c3, c4 = st.columns(4)
    profile_counts = bundle.catchment_summary["catchment_profile_type"].value_counts().to_dict()
    with c1:
        st.metric("Stores Analyzed", len(bundle.catchment_summary))
    with c2:
        st.metric("Hyper-Local (Walkable)", profile_counts.get("Hyper-Local (Walkable)", 0))
    with c3:
        st.metric("District-Level", profile_counts.get("District-Level", 0))
    with c4:
        st.metric("Regional Destination", profile_counts.get("Regional Destination", 0))

    st.markdown("---")
    col_a, col_b = st.columns(2)
    with col_a:
        if not bundle.distance_catchment.empty:
            st.plotly_chart(chart_distance_band_distribution(bundle.distance_catchment), width="stretch")
    with col_b:
        if not bundle.visitor_origin.empty:
            st.plotly_chart(chart_visitor_origin_zones(bundle.visitor_origin), width="stretch")

    st.plotly_chart(chart_catchment_profile_comparison(bundle.catchment_summary), width="stretch")

    st.markdown("### Catchment Polygons & Overlap Lenses (Kepler.gl)")
    try:
        html_str = render_kepler_html(
            bundle=bundle,
            visible_layers={
                "retail_stores": True,
                "store_catchments": True,
                "catchment_overlap": True,
                "commercial_zones": True,
                "gps_mobility_heatmap": False,
                "footfall_hexagons": False,
                "cannibalization_risk": False,
            },
            height=540,
            include_layer_keys=["retail_stores", "store_catchments", "catchment_overlap", "commercial_zones"],
        )
        if html_str:
            embed_kepler_html(html_str, height=560)
    except Exception as exc:
        st.error(f"Unable to render catchment map: {exc}")

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.markdown("#### Store Catchment Scorecard")
        st.dataframe(
            bundle.catchment_summary[[
                "store_id", "store_name", "store_category", "catchment_profile_type",
                "primary_catchment_pct", "secondary_catchment_pct", "avg_visitor_distance_km", "dominant_origin_zone_name"
            ]],
            width="stretch",
            hide_index=True,
        )
    with col_t2:
        st.markdown("#### Top Catchment Overlap Pairs (3 km Radius)")
        if not bundle.catchment_overlap.empty:
            st.dataframe(
                bundle.catchment_overlap[[
                    "store_a_name", "store_b_name", "distance_between_stores_km",
                    "intersection_area_sq_km", "store_a_overlap_percentage", "intersection_over_union"
                ]].head(20),
                width="stretch",
                hide_index=True,
            )
