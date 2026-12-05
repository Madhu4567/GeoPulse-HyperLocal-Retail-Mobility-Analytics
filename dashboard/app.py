"""
GeoPulse – Hyper-Local Retail Mobility Analytics Dashboard
==========================================================
Main Streamlit application entry point integrating Kepler.gl interactive maps,
Plotly analytical visualizations, and Phase 2–4 retail mobility datasets.

Run locally:
    streamlit run dashboard/app.py
"""

from pathlib import Path
import sys
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from dashboard.data.data_loader import load_dashboard_data
from dashboard.data.data_cache import clear_cache
from dashboard.components.filters import apply_filters
from dashboard.components.navigation import render_header, render_sidebar_filters
from dashboard.pages import overview, footfall, geographic_analysis, catchment_analysis, cannibalization


def _load_custom_css() -> None:
    css_path = Path(__file__).resolve().parent / "assets" / "styles.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def main() -> None:
    st.set_page_config(
        page_title="GeoPulse – Retail Mobility Analytics",
        page_icon="📍",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _load_custom_css()

    if st.sidebar.button("Refresh Analytical Data", width="stretch"):
        clear_cache()
        st.rerun()

    with st.spinner("Loading GeoPulse geospatial datasets..."):
        raw_bundle = load_dashboard_data()

    render_header(raw_bundle)

    if raw_bundle.stores.empty and raw_bundle.visits.empty:
        st.error(
            "Core analytical datasets (`store_zone_mapping.csv`, `visit_zone_mapping.csv`) "
            "are missing or empty. Execute Phase 2–4 pipelines before launching the dashboard."
        )
        return

    active_section, filter_state = render_sidebar_filters(raw_bundle)
    filtered_bundle = apply_filters(raw_bundle, filter_state)

    page_router = {
        "Executive Overview": overview.render,
        "Footfall Analytics": footfall.render,
        "Geographic Analysis": geographic_analysis.render,
        "Catchment Analysis": catchment_analysis.render,
        "Cannibalization Analysis": cannibalization.render,
    }
    renderer = page_router.get(active_section, overview.render)
    renderer(filtered_bundle)


if __name__ == "__main__":
    main()
