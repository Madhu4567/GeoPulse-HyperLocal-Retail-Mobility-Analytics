"""
GeoPulse KPI Cards Component
============================
Computes exact portfolio KPIs directly from filtered analytical datasets
(never hardcoded) and renders clean executive metric cards in Streamlit.
"""

from typing import Dict, Any
from dashboard.data.data_loader import DashboardDataBundle


def compute_kpis(bundle: DashboardDataBundle) -> Dict[str, Any]:
    """Compute the 6 core GeoPulse KPIs strictly from the active data bundle."""
    total_stores = int(bundle.stores["store_id"].nunique()) if not bundle.stores.empty else 0

    if not bundle.visits.empty:
        total_visits = int(len(bundle.visits))
        unique_visitors = int(bundle.visits["user_id"].nunique())
        avg_dwell_time = round(float(bundle.visits["dwell_time_minutes"].mean()), 2)
    elif not bundle.store_footfall.empty:
        total_visits = int(bundle.store_footfall["total_visits"].sum())
        unique_visitors = int(bundle.store_footfall["unique_visitors"].max())
        avg_dwell_time = round(float(bundle.store_footfall["avg_dwell_time_minutes"].mean()), 2)
    else:
        total_visits = 0
        unique_visitors = 0
        avg_dwell_time = 0.0

    total_zones = int(bundle.zones["zone_id"].nunique()) if not bundle.zones.empty else 0

    if not bundle.cannibalization_scores.empty:
        high_risk_pairs = int((bundle.cannibalization_scores["risk_tier"] == "High Risk").sum())
    else:
        high_risk_pairs = 0

    return {
        "total_stores": total_stores,
        "total_visits": total_visits,
        "unique_visitors": unique_visitors,
        "total_commercial_zones": total_zones,
        "avg_dwell_time_minutes": avg_dwell_time,
        "high_risk_store_pairs": high_risk_pairs,
    }


def render_kpi_cards(bundle: DashboardDataBundle) -> Dict[str, Any]:
    """Render the 6 KPI overview cards in a 6-column Streamlit layout."""
    import streamlit as st

    kpis = compute_kpis(bundle)
    cols = st.columns(6)

    cards = [
        ("Active Stores", f"{kpis['total_stores']:,}", "Retail network"),
        ("Total Visits", f"{kpis['total_visits']:,}", "Dwell >= 5 min"),
        ("Unique Visitors", f"{kpis['unique_visitors']:,}", "Anonymized IDs"),
        ("Commercial Zones", f"{kpis['total_commercial_zones']:,}", "Manhattan polygons"),
        ("Avg Dwell Time", f"{kpis['avg_dwell_time_minutes']:.2f} min", "Confirmed visits"),
        ("High-Risk Pairs", f"{kpis['high_risk_store_pairs']:,}", "Score >= 60.0"),
    ]

    for col, (label, value, delta) in zip(cols, cards):
        with col:
            st.metric(label=label, value=value, delta=delta, delta_color="off")

    return kpis
