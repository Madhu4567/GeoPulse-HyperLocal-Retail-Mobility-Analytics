"""
GeoPulse Dashboard Navigation & Header Component
================================================
Renders consistent header branding, refresh metadata, missing-dataset diagnostics,
and section navigation tabs.
"""

from typing import List
from dashboard.data.data_loader import DashboardDataBundle


SECTIONS: List[str] = [
    "Executive Overview",
    "Footfall Analytics",
    "Geographic Analysis",
    "Catchment Analysis",
    "Cannibalization Analysis",
]


def render_header(bundle: DashboardDataBundle) -> None:
    """Render top GeoPulse banner, subtitle, and dataset health status."""
    import streamlit as st

    col_title, col_meta = st.columns([3, 1])
    with col_title:
        st.markdown(
            """
            <div class="geopulse-header">
                <div class="geopulse-badge">GEOPULSE ANALYTICS PLATFORM</div>
                <h1 class="geopulse-title">GeoPulse – Hyper-Local Retail Mobility Analytics</h1>
                <p class="geopulse-subtitle">Geospatial Intelligence for Smarter Retail Location Decisions</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_meta:
        st.markdown(
            f"""
            <div class="geopulse-refresh-card">
                <div class="refresh-label">Last Data Refresh</div>
                <div class="refresh-value">{bundle.loaded_at or "N/A"}</div>
                <div class="refresh-sub">Study Area: Manhattan, NYC (WGS84)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    issues = bundle.missing_or_invalid_datasets()
    if issues:
        with st.expander(f"Data Health Notice ({len(issues)} dataset issue(s) detected)", expanded=False):
            for name, res in issues.items():
                st.warning(f"**{name}**: {res.message}")


def render_sidebar_filters(bundle: DashboardDataBundle):
    """Render all 7 interactive global sidebar filters and return FilterState."""
    import streamlit as st
    from dashboard.components.filters import FilterState, get_filter_options

    opts = get_filter_options(bundle)

    st.sidebar.markdown("## Navigation")
    active_section = st.sidebar.radio(
        "Dashboard Section",
        SECTIONS,
        index=0,
        label_visibility="collapsed",
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("## Global Filters")

    # 1. Date Range
    min_d = pd_to_date(opts["min_date"])
    max_d = pd_to_date(opts["max_date"])
    selected_dates = st.sidebar.date_input(
        "1. Date Range",
        value=(min_d, max_d),
        min_value=min_d,
        max_value=max_d,
    )
    if isinstance(selected_dates, (list, tuple)) and len(selected_dates) == 2:
        date_range = (selected_dates[0].strftime("%Y-%m-%d"), selected_dates[1].strftime("%Y-%m-%d"))
    else:
        date_range = (opts["min_date"], opts["max_date"])

    # 2. Geographic Region
    selected_regions = st.sidebar.multiselect(
        "2. Geographic Region",
        options=opts["regions"],
        default=[],
        placeholder="All Manhattan Regions",
    )

    # 3. Commercial Zone
    zone_lookup = dict(opts["commercial_zones"])
    selected_zones = st.sidebar.multiselect(
        "3. Commercial Zone",
        options=list(zone_lookup.keys()),
        format_func=lambda z: zone_lookup.get(z, z),
        default=[],
        placeholder="All Commercial Zones",
    )

    # 4. Store Category
    selected_categories = st.sidebar.multiselect(
        "4. Store Category",
        options=opts["store_categories"],
        default=[],
        placeholder="All Categories",
    )

    # 5. Store
    store_lookup = dict(opts["stores"])
    selected_stores = st.sidebar.multiselect(
        "5. Store",
        options=list(store_lookup.keys()),
        format_func=lambda s: store_lookup.get(s, s),
        default=[],
        placeholder="All Active Stores",
    )

    # 6. Catchment Category
    selected_catchment_profiles = st.sidebar.multiselect(
        "6. Catchment Category (Profile)",
        options=opts["catchment_profiles"],
        default=[],
        placeholder="All Catchment Profiles",
    )
    selected_catchment_tiers = st.sidebar.multiselect(
        "Catchment Buffer Rings",
        options=opts["catchment_tiers"],
        default=["primary", "secondary", "tertiary"],
        format_func=lambda t: {"primary": "Primary (1 km)", "secondary": "Secondary (3 km)", "tertiary": "Tertiary (5 km)"}.get(t, t),
    )

    # 7. Cannibalization Risk
    selected_risk_tiers = st.sidebar.multiselect(
        "7. Cannibalization Risk Tier",
        options=opts["risk_tiers"],
        default=[],
        placeholder="All Risk Tiers",
    )

    state = FilterState(
        date_range=date_range,
        stores=selected_stores,
        store_categories=selected_categories,
        commercial_zones=selected_zones,
        catchment_profiles=selected_catchment_profiles,
        catchment_tiers=selected_catchment_tiers,
        risk_tiers=selected_risk_tiers,
        regions=selected_regions,
    )
    return active_section, state


def pd_to_date(date_str: str):
    """Convert YYYY-MM-DD string to Python date object."""
    from datetime import datetime
    return datetime.strptime(date_str, "%Y-%m-%d").date()
