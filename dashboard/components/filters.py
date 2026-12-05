"""
GeoPulse Global Filters Engine
==============================
Defines the global filter state and pure filtering logic that updates KPI cards,
charts, tables, and Kepler.gl map layers consistently across the entire dashboard.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple
import pandas as pd

from dashboard.data.data_loader import DashboardDataBundle


@dataclass
class FilterState:
    """Global dashboard filter selections."""

    date_range: Optional[Tuple[str, str]] = None
    stores: List[str] = field(default_factory=list)          # store_id list; empty = all
    store_categories: List[str] = field(default_factory=list)
    commercial_zones: List[str] = field(default_factory=list)  # zone_id list; empty = all
    catchment_profiles: List[str] = field(default_factory=list)  # Hyper-Local / District / Regional
    catchment_tiers: List[str] = field(default_factory=lambda: ["primary", "secondary", "tertiary"])
    risk_tiers: List[str] = field(default_factory=list)       # High Risk / Medium Risk / Low Risk
    regions: List[str] = field(default_factory=list)


def get_filter_options(bundle: DashboardDataBundle) -> dict:
    """Extract sorted unique options for all 7 global filters from loaded bundle."""
    stores_df = bundle.stores
    visits_df = bundle.visits
    zones_df = bundle.zones

    min_date = str(visits_df["visit_date"].min()) if not visits_df.empty else "2026-11-01"
    max_date = str(visits_df["visit_date"].max()) if not visits_df.empty else "2026-11-07"

    store_options = []
    if not stores_df.empty:
        store_options = [
            (r["store_id"], f"{r['store_id']} | {r['store_name']}")
            for _, r in stores_df.sort_values("store_id").iterrows()
        ]

    category_options = (
        sorted(stores_df["store_category"].dropna().unique().tolist())
        if not stores_df.empty
        else []
    )

    zone_options = []
    if not stores_df.empty:
        zone_map = stores_df[["zone_id", "zone_name"]].drop_duplicates().sort_values("zone_id")
        zone_options = [(r["zone_id"], f"{r['zone_id']} | {r['zone_name']}") for _, r in zone_map.iterrows()]
    if not zones_df.empty:
        existing_zids = {z[0] for z in zone_options}
        for _, r in zones_df.iterrows():
            if r["zone_id"] not in existing_zids:
                zone_options.append((r["zone_id"], f"{r['zone_id']} | {r['zone_name']}"))
        zone_options = sorted(zone_options, key=lambda x: x[0])

    catchment_profile_options = (
        sorted(stores_df["catchment_profile_type"].dropna().unique().tolist())
        if not stores_df.empty and "catchment_profile_type" in stores_df.columns
        else ["Hyper-Local (Walkable)", "District-Level", "Regional Destination"]
    )

    risk_tier_options = ["High Risk", "Medium Risk", "Low Risk"]

    region_options = (
        sorted(stores_df["region"].dropna().unique().tolist())
        if not stores_df.empty and "region" in stores_df.columns
        else []
    )

    return {
        "min_date": min_date,
        "max_date": max_date,
        "stores": store_options,
        "store_categories": category_options,
        "commercial_zones": zone_options,
        "catchment_profiles": catchment_profile_options,
        "catchment_tiers": ["primary", "secondary", "tertiary"],
        "risk_tiers": risk_tier_options,
        "regions": region_options,
    }


def apply_filters(bundle: DashboardDataBundle, state: FilterState) -> DashboardDataBundle:
    """Apply FilterState consistently across all datasets in the bundle."""
    stores_df = bundle.stores.copy()
    visits_df = bundle.visits.copy()
    gps_df = bundle.gps_aggregated.copy()
    zones_df = bundle.zones.copy()
    zone_footfall_df = bundle.zone_footfall.copy()
    store_footfall_df = bundle.store_footfall.copy()
    store_perf_df = bundle.store_performance.copy()
    dist_catch_df = bundle.distance_catchment.copy()
    vis_orig_df = bundle.visitor_origin.copy()
    catch_sum_df = bundle.catchment_summary.copy()
    catch_geom_df = bundle.catchment_geometries.copy()
    catch_ov_df = bundle.catchment_overlap.copy()
    shared_df = bundle.shared_visitors.copy()
    risk_df = bundle.cannibalization_scores.copy()
    store_risk_df = bundle.store_cannibalization_summary.copy()

    # 1. Filter stores by Store, Store Category, Commercial Zone, Catchment Profile, Region
    if not stores_df.empty:
        if state.stores:
            stores_df = stores_df[stores_df["store_id"].isin(state.stores)]
        if state.store_categories:
            stores_df = stores_df[stores_df["store_category"].isin(state.store_categories)]
        if state.commercial_zones:
            stores_df = stores_df[stores_df["zone_id"].isin(state.commercial_zones)]
        if state.catchment_profiles and "catchment_profile_type" in stores_df.columns:
            stores_df = stores_df[stores_df["catchment_profile_type"].isin(state.catchment_profiles)]
        if state.regions and "region" in stores_df.columns:
            stores_df = stores_df[stores_df["region"].isin(state.regions)]

    # 2. Filter cannibalization scores first if risk_tiers selected, then optionally scope stores
    if not risk_df.empty:
        if state.risk_tiers:
            risk_df = risk_df[risk_df["risk_tier"].isin(state.risk_tiers)]

    selected_store_ids = set(stores_df["store_id"].tolist()) if not stores_df.empty else set()
    store_filters_active = bool(
        state.stores or state.store_categories or state.commercial_zones
        or state.catchment_profiles or state.regions
    )

    # 3. Filter visits by selected stores and date range
    if not visits_df.empty:
        if store_filters_active:
            visits_df = visits_df[visits_df["store_id"].isin(selected_store_ids)]
        if state.date_range and len(state.date_range) == 2:
            start_d, end_d = state.date_range
            visits_df = visits_df[
                (visits_df["visit_date"] >= start_d) & (visits_df["visit_date"] <= end_d)
            ]

    # 4. Filter aggregated GPS density bins by Date Range and Region bounding box if active
    if not gps_df.empty:
        if state.date_range and len(state.date_range) == 2:
            start_d, end_d = state.date_range
            gps_df = gps_df[(gps_df["obs_date"] >= start_d) & (gps_df["obs_date"] <= end_d)]
        if state.regions and not stores_df.empty:
            lat_pad, lon_pad = 0.015, 0.015
            gps_df = gps_df[
                (gps_df["latitude"] >= stores_df["latitude"].min() - lat_pad)
                & (gps_df["latitude"] <= stores_df["latitude"].max() + lat_pad)
                & (gps_df["longitude"] >= stores_df["longitude"].min() - lon_pad)
                & (gps_df["longitude"] <= stores_df["longitude"].max() + lon_pad)
            ]

    # 5. Recompute dynamic store/zone footfall metrics when Date Range or Store filters narrow visits
    date_filtered = False
    if not bundle.visits.empty and state.date_range and len(state.date_range) == 2:
        orig_min = str(bundle.visits["visit_date"].min())
        orig_max = str(bundle.visits["visit_date"].max())
        date_filtered = (state.date_range[0] > orig_min) or (state.date_range[1] < orig_max)

    if store_filters_active:
        if not store_footfall_df.empty:
            store_footfall_df = store_footfall_df[store_footfall_df["store_id"].isin(selected_store_ids)]
        if not store_perf_df.empty:
            store_perf_df = store_perf_df[store_perf_df["store_id"].isin(selected_store_ids)]

    if date_filtered and not store_footfall_df.empty:
        if visits_df.empty:
            store_footfall_df = store_footfall_df.iloc[0:0].copy()
        else:
            dyn_sf = (
                visits_df.groupby(["store_id", "store_name", "store_category", "zone_id", "zone_name"], as_index=False)
                .agg(
                    total_visits=("visit_id", "count"),
                    unique_visitors=("user_id", "nunique"),
                    avg_dwell_time_minutes=("dwell_time_minutes", "mean"),
                )
            )
            dyn_sf["avg_dwell_time_minutes"] = dyn_sf["avg_dwell_time_minutes"].round(2)
            dyn_sf["repeat_visit_rate_pct"] = (
                ((dyn_sf["total_visits"] - dyn_sf["unique_visitors"]) / dyn_sf["total_visits"].clip(lower=1)) * 100.0
            ).round(2)
            dyn_sf["store_footfall_rank"] = dyn_sf["total_visits"].rank(ascending=False, method="min").astype(int)
            store_footfall_df = dyn_sf.sort_values("total_visits", ascending=False)

    # 6. Filter commercial zones & zone_footfall
    if not zones_df.empty:
        if state.commercial_zones:
            zones_df = zones_df[zones_df["zone_id"].isin(state.commercial_zones)]
        if state.regions and "region" in zones_df.columns:
            zones_df = zones_df[zones_df["region"].isin(state.regions)]

    allowed_zone_ids = set(zones_df["zone_id"].tolist()) if not zones_df.empty else set()
    if not zone_footfall_df.empty:
        if state.commercial_zones or state.regions:
            zone_footfall_df = zone_footfall_df[zone_footfall_df["zone_id"].isin(allowed_zone_ids)]
        if (date_filtered or state.stores or state.store_categories or state.catchment_profiles) and not visits_df.empty:
            z_visits = visits_df[visits_df["zone_id"].isin(allowed_zone_ids)]
            if not z_visits.empty:
                dyn_zf = (
                    z_visits.groupby(["zone_id", "zone_name"], as_index=False)
                    .agg(
                        store_count=("store_id", "nunique"),
                        total_zone_visits=("visit_id", "count"),
                        unique_visitors=("user_id", "nunique"),
                        avg_dwell_time_minutes=("dwell_time_minutes", "mean"),
                    )
                )
                zone_meta = zone_footfall_df[["zone_id", "zone_type", "area_sq_km"]].drop_duplicates()
                zone_footfall_df = zone_meta.merge(dyn_zf, on="zone_id", how="left").fillna(
                    {"store_count": 0, "total_zone_visits": 0, "unique_visitors": 0, "avg_dwell_time_minutes": 0.0}
                )
                zone_footfall_df["store_count"] = zone_footfall_df["store_count"].astype(int)
                zone_footfall_df["total_zone_visits"] = zone_footfall_df["total_zone_visits"].astype(int)
                zone_footfall_df["unique_visitors"] = zone_footfall_df["unique_visitors"].astype(int)
                zone_footfall_df["avg_dwell_time_minutes"] = zone_footfall_df["avg_dwell_time_minutes"].round(2)
                zone_footfall_df["visits_per_sq_km"] = (
                    zone_footfall_df["total_zone_visits"] / zone_footfall_df["area_sq_km"].clip(lower=0.01)
                ).round(2)
            else:
                zone_footfall_df["store_count"] = 0
                zone_footfall_df["total_zone_visits"] = 0
                zone_footfall_df["unique_visitors"] = 0

    # 7. Filter catchment datasets
    if store_filters_active:
        if not dist_catch_df.empty:
            dist_catch_df = dist_catch_df[dist_catch_df["store_id"].isin(selected_store_ids)]
        if not vis_orig_df.empty:
            vis_orig_df = vis_orig_df[vis_orig_df["store_id"].isin(selected_store_ids)]
        if not catch_sum_df.empty:
            catch_sum_df = catch_sum_df[catch_sum_df["store_id"].isin(selected_store_ids)]
        if not catch_geom_df.empty:
            catch_geom_df = catch_geom_df[catch_geom_df["store_id"].isin(selected_store_ids)]
        if not store_risk_df.empty:
            store_risk_df = store_risk_df[store_risk_df["store_id"].isin(selected_store_ids)]

    if state.catchment_tiers and not catch_geom_df.empty:
        catch_geom_df = catch_geom_df[catch_geom_df["catchment_tier"].isin(state.catchment_tiers)]

    # 8. Filter pairwise datasets (if 1 store selected, show all pairs involving it; if >1, show pairs inside set)
    def _filter_pairs(df: pd.DataFrame) -> pd.DataFrame:
        if df.empty or not store_filters_active:
            return df
        if len(selected_store_ids) == 1:
            only_id = next(iter(selected_store_ids))
            return df[(df["store_a_id"] == only_id) | (df["store_b_id"] == only_id)]
        return df[df["store_a_id"].isin(selected_store_ids) & df["store_b_id"].isin(selected_store_ids)]

    catch_ov_df = _filter_pairs(catch_ov_df)
    shared_df = _filter_pairs(shared_df)
    risk_df = _filter_pairs(risk_df)

    # Also align catch_ov_df with risk_df pairs if risk_tiers filter is active
    if state.risk_tiers and not risk_df.empty and not catch_ov_df.empty:
        allowed_pairs = set(zip(risk_df["store_a_id"], risk_df["store_b_id"]))
        mask = catch_ov_df.apply(lambda r: (r["store_a_id"], r["store_b_id"]) in allowed_pairs, axis=1)
        catch_ov_df = catch_ov_df[mask]
    elif state.risk_tiers and risk_df.empty and not catch_ov_df.empty:
        catch_ov_df = catch_ov_df.iloc[0:0].copy()

    return DashboardDataBundle(
        stores=stores_df,
        visits=visits_df,
        gps_aggregated=gps_df,
        zones=zones_df,
        zone_footfall=zone_footfall_df,
        store_footfall=store_footfall_df,
        store_performance=store_perf_df,
        distance_catchment=dist_catch_df,
        visitor_origin=vis_orig_df,
        catchment_summary=catch_sum_df,
        catchment_geometries=catch_geom_df,
        catchment_overlap=catch_ov_df,
        shared_visitors=shared_df,
        cannibalization_scores=risk_df,
        store_cannibalization_summary=store_risk_df,
        zones_geojson=bundle.zones_geojson,
        catchment_geojson=bundle.catchment_geojson,
        validations=bundle.validations,
        loaded_at=bundle.loaded_at,
    )
