"""
Section 3: Geographic Analysis Page
===================================
Full interactive Kepler.gl geospatial explorer supporting all 7 map layers,
layer toggles, adjustable hexagon resolution, privacy-safe aggregated GPS layers,
and standalone HTML map export.
"""

import streamlit as st

from dashboard.data.data_loader import DashboardDataBundle
from dashboard.components.map_layers import build_all_map_layers
from dashboard.maps.map_generator import render_kepler_html, embed_kepler_html


def render(bundle: DashboardDataBundle) -> None:
    st.subheader("Interactive Kepler.gl Geospatial Explorer")
    st.info(
        "**Mobility vs. Visits Distinction:** Layer 2 (`GPS Mobility Density`) aggregates anonymized GPS "
        "observations on an ~11m spatial grid without exposing individual trajectories (`user_id`). "
        "Not every GPS ping represents a store visit; confirmed visits require $\\le 50\\text{m}$ proximity and $\\ge 5\\text{ min}$ dwell."
    )

    with st.expander("Map Layer Controls & Hexagon Resolution", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            show_stores = st.checkbox("1. Retail Store Locations", value=True)
            show_zones = st.checkbox("4. Commercial Zone Polygons", value=True)
        with c2:
            show_heatmap = st.checkbox("2. GPS Mobility Heatmap", value=True)
            show_hexagons = st.checkbox("3. Hexagon Aggregation (Visits)", value=False)
        with c3:
            show_catchments = st.checkbox("5. Store Catchment Polygons", value=False)
            show_overlap = st.checkbox("6. Catchment Overlap Lenses", value=False)
        with c4:
            show_risk = st.checkbox("7. Cannibalization Risk Links", value=True)
            hex_radius = st.slider("Hexagon Radius (km)", min_value=0.10, max_value=1.00, value=0.25, step=0.05)

    visible_layers = {
        "retail_stores": show_stores,
        "gps_mobility_heatmap": show_heatmap,
        "footfall_hexagons": show_hexagons,
        "commercial_zones": show_zones,
        "store_catchments": show_catchments,
        "catchment_overlap": show_overlap,
        "cannibalization_risk": show_risk,
    }

    layers_data = build_all_map_layers(bundle)
    counts_cols = st.columns(7)
    labels = [
        ("Stores", "retail_stores"),
        ("GPS Grid Bins", "gps_mobility_heatmap"),
        ("Visit Hex Src", "footfall_hexagons"),
        ("Zones", "commercial_zones"),
        ("Catchments", "store_catchments"),
        ("Overlap Lenses", "catchment_overlap"),
        ("Risk Links", "cannibalization_risk"),
    ]
    for col, (lbl, key) in zip(counts_cols, labels):
        with col:
            st.metric(lbl, f"{len(layers_data.get(key, [])):,}")

    try:
        html_str = render_kepler_html(
            bundle=bundle,
            visible_layers=visible_layers,
            hexagon_radius_km=hex_radius,
            height=680,
        )
        if html_str:
            embed_kepler_html(html_str, height=700)
            st.download_button(
                label="Export Interactive Kepler.gl Map (.html)",
                data=html_str,
                file_name="geopulse_kepler_map.html",
                mime="text/html",
            )
        else:
            st.warning("No spatial layers matched the current global filter selection.")
    except Exception as exc:
        st.error(f"Kepler.gl rendering failed: {exc}")
