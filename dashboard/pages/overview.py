"""
Section 1: Executive Overview Page
==================================
Displays KPI cards, store footfall comparison, commercial zone footfall comparison,
top-performing stores & zones, and an interactive Kepler.gl overview map.
"""

import streamlit as st

from dashboard.data.data_loader import DashboardDataBundle
from dashboard.components.kpi_cards import render_kpi_cards
from dashboard.components.charts import (
    chart_store_footfall_comparison,
    chart_zone_footfall_comparison,
)
from dashboard.maps.map_generator import render_kepler_html, embed_kepler_html


def render(bundle: DashboardDataBundle) -> None:
    st.subheader("Executive Overview")
    render_kpi_cards(bundle)

    if bundle.stores.empty and bundle.visits.empty:
        st.info("No records match the current filter selection. Adjust sidebar filters to restore results.")
        return

    st.markdown("---")

    col_left, col_right = st.columns(2)
    with col_left:
        if not bundle.store_footfall.empty:
            st.plotly_chart(chart_store_footfall_comparison(bundle.store_footfall, top_n=12), width="stretch")
        else:
            st.warning("Store footfall dataset unavailable for the current filter.")

    with col_right:
        if not bundle.zone_footfall.empty:
            st.plotly_chart(chart_zone_footfall_comparison(bundle.zone_footfall), width="stretch")
        else:
            st.warning("Commercial zone footfall dataset unavailable for the current filter.")

    st.markdown("### Interactive Portfolio Map (Stores, Commercial Zones & High-Risk Links)")
    st.caption(
        "Explore store locations, commercial zone boundaries, and mobility-based cannibalization risk arcs. "
        "Switch to **Geographic Analysis** for all 7 Kepler.gl layers."
    )
    try:
        html_str = render_kepler_html(
            bundle,
            visible_layers={
                "retail_stores": True,
                "commercial_zones": True,
                "cannibalization_risk": True,
                "gps_mobility_heatmap": False,
                "footfall_hexagons": False,
                "store_catchments": False,
                "catchment_overlap": False,
            },
            height=520,
            include_layer_keys=["retail_stores", "commercial_zones", "cannibalization_risk"],
        )
        if html_str:
            embed_kepler_html(html_str, height=540)
        else:
            st.info("No spatial features available to render on the overview map for current filters.")
    except Exception as exc:
        st.error(f"Unable to render Kepler.gl map: {exc}")

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.markdown("#### Top-Performing Retail Stores")
        if not bundle.store_footfall.empty:
            top_stores = bundle.store_footfall[[
                "store_id", "store_name", "store_category", "total_visits", "unique_visitors", "avg_dwell_time_minutes", "repeat_visit_rate_pct"
            ]].head(10)
            st.dataframe(top_stores, width="stretch", hide_index=True)

    with col_t2:
        st.markdown("#### Top Commercial Zones")
        if not bundle.zone_footfall.empty:
            top_zones = bundle.zone_footfall[[
                "zone_id", "zone_name", "zone_type", "store_count", "total_zone_visits", "unique_visitors", "visits_per_sq_km"
            ]].sort_values("total_zone_visits", ascending=False)
            st.dataframe(top_zones, width="stretch", hide_index=True)
