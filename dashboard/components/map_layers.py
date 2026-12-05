"""
GeoPulse Map Layers Data Preparation
====================================
Constructs clean, privacy-safe, Kepler.gl-ready datasets for all 7 required map layers:
1. Retail Store Locations (Point)
2. GPS Mobility Heatmap (Aggregated Spatial Grid Bins — No user_id)
3. Hexagon Aggregation (Visit Intensity Bins)
4. Commercial Zone Polygons (WKT Polygon)
5. Store Catchment Areas (WKT Polygon — Primary / Secondary / Tertiary)
6. Catchment Overlap Regions (WKT Intersection Polygon)
7. Cannibalization Risk Links (Store-Pair Arc / Line)
"""

from typing import Dict, Any, Optional
import pandas as pd

from dashboard.data.data_loader import DashboardDataBundle


def _compute_wkt_intersection(wkt_a: str, wkt_b: str) -> Optional[str]:
    """Compute exact geometric intersection WKT between two WKT polygons using Shapely."""
    try:
        from shapely import wkt as shapely_wkt
        poly_a = shapely_wkt.loads(wkt_a)
        poly_b = shapely_wkt.loads(wkt_b)
        inter = poly_a.intersection(poly_b)
        if inter.is_empty:
            return None
        if inter.geom_type in ("Polygon", "MultiPolygon"):
            return inter.wkt
        return None
    except Exception:
        return None


def prepare_retail_stores_layer(bundle: DashboardDataBundle) -> pd.DataFrame:
    """Layer 1: Retail store point markers enriched with dynamic/filtered footfall KPIs."""
    if bundle.stores.empty:
        return pd.DataFrame()

    df = bundle.stores.copy()
    # Update total_visits / unique_visitors from filtered store_footfall if available
    if not bundle.store_footfall.empty:
        sf = bundle.store_footfall[["store_id", "total_visits", "unique_visitors", "avg_dwell_time_minutes"]].copy()
        df = df.drop(columns=[c for c in ["total_visits", "unique_visitors", "avg_dwell_time_minutes"] if c in df.columns])
        df = df.merge(sf, on="store_id", how="left")

    for col in ["total_visits", "unique_visitors"]:
        if col in df.columns:
            df[col] = df[col].fillna(0).astype(int)
        else:
            df[col] = 0

    if "avg_dwell_time_minutes" in df.columns:
        df["avg_dwell_time_minutes"] = df["avg_dwell_time_minutes"].fillna(0.0).round(2)
    else:
        df["avg_dwell_time_minutes"] = 0.0

    keep_cols = [
        "store_id", "store_name", "store_category", "zone_id", "zone_name",
        "region", "latitude", "longitude", "total_visits", "unique_visitors",
        "avg_dwell_time_minutes", "catchment_profile_type", "overall_store_vulnerability",
    ]
    return df[[c for c in keep_cols if c in df.columns]].copy()


def prepare_gps_heatmap_layer(bundle: DashboardDataBundle) -> pd.DataFrame:
    """Layer 2: Privacy-safe aggregated GPS mobility observations (excludes user_id)."""
    if bundle.gps_aggregated.empty:
        return pd.DataFrame()

    df = bundle.gps_aggregated.copy()
    # Collapse across hours if large, keeping spatial bin + observation_count for fast WebGL rendering
    agg = (
        df.groupby(["latitude", "longitude", "data_source"], as_index=False)["observation_count"]
        .sum()
    )
    return agg


def prepare_hexagon_layer(bundle: DashboardDataBundle) -> pd.DataFrame:
    """Layer 3: Hexagon aggregation source using confirmed store visit coordinates."""
    if bundle.visits.empty:
        return pd.DataFrame()

    df = bundle.visits.copy()
    if "latitude" not in df.columns or "longitude" not in df.columns:
        return pd.DataFrame()

    df = df.dropna(subset=["latitude", "longitude"])
    agg = (
        df.groupby(["store_id", "store_name", "store_category", "latitude", "longitude"], as_index=False)
        .agg(
            visit_count=("visit_id", "count"),
            unique_visitors=("user_id", "nunique"),
        )
    )
    agg["metric_label"] = "Confirmed Store Visits (Dwell >= 5 min)"
    return agg


def prepare_commercial_zones_layer(bundle: DashboardDataBundle) -> pd.DataFrame:
    """Layer 4: Commercial zone polygons enriched with zone footfall metrics."""
    if bundle.zones.empty:
        return pd.DataFrame()

    df = bundle.zones.copy()
    if not bundle.zone_footfall.empty:
        zf = bundle.zone_footfall[[
            "zone_id", "store_count", "total_zone_visits", "unique_visitors", "avg_dwell_time_minutes", "visits_per_sq_km"
        ]].copy()
        df = df.merge(zf, on="zone_id", how="left")
    else:
        df["store_count"] = 0
        df["total_zone_visits"] = 0
        df["unique_visitors"] = 0
        df["avg_dwell_time_minutes"] = 0.0
        df["visits_per_sq_km"] = 0.0

    df["total_visits"] = df["total_zone_visits"].fillna(0).astype(int)
    df["unique_visitors"] = df["unique_visitors"].fillna(0).astype(int)
    df["store_count"] = df["store_count"].fillna(0).astype(int)
    df["area_sq_km"] = df["area_sq_km"].round(3)

    keep_cols = [
        "zone_id", "zone_name", "zone_type", "region", "area_sq_km",
        "store_count", "total_visits", "unique_visitors", "visits_per_sq_km", "geometry",
    ]
    return df[[c for c in keep_cols if c in df.columns]].copy()


def prepare_store_catchments_layer(bundle: DashboardDataBundle) -> pd.DataFrame:
    """Layer 5: Geodesic store catchment polygons (Primary 1km, Secondary 3km, Tertiary 5km)."""
    if bundle.catchment_geometries.empty:
        return pd.DataFrame()

    df = bundle.catchment_geometries.copy()
    if not bundle.catchment_summary.empty:
        cs = bundle.catchment_summary[[
            "store_id", "total_unique_visitors", "total_visits", "catchment_profile_type"
        ]].copy()
        df = df.merge(cs, on="store_id", how="left")
    else:
        df["total_unique_visitors"] = 0
        df["total_visits"] = 0
        df["catchment_profile_type"] = "Unknown"

    df["catchment_category"] = df["catchment_tier"].str.title() + " (" + df["radius_km"].astype(str) + " km)"
    df["area_sq_km"] = df["area_sq_km"].round(2)
    df["unique_visitors"] = df["total_unique_visitors"].fillna(0).astype(int)
    df["total_visits"] = df["total_visits"].fillna(0).astype(int)

    keep_cols = [
        "store_id", "store_name", "store_category", "catchment_tier",
        "catchment_category", "catchment_profile_type", "radius_km",
        "area_sq_km", "unique_visitors", "total_visits", "geometry",
    ]
    return df[[c for c in keep_cols if c in df.columns]].copy()


def prepare_catchment_overlap_layer(bundle: DashboardDataBundle, max_pairs: int = 80) -> pd.DataFrame:
    """Layer 6: Overlapping geographic catchment lens polygons for intersecting store pairs."""
    if bundle.catchment_overlap.empty or bundle.catchment_geometries.empty:
        return pd.DataFrame()

    # Filter to overlapping pairs (> 0 area) and sort by IoU descending for clean map rendering
    ov = bundle.catchment_overlap[bundle.catchment_overlap["intersection_area_sq_km"] > 0].copy()
    if ov.empty:
        return pd.DataFrame()

    ov = ov.sort_values("intersection_over_union", ascending=False).head(max_pairs).copy()

    # Get 3km (secondary) WKT polygon per store
    geom_3km = bundle.catchment_geometries[bundle.catchment_geometries["radius_km"] == 3.0]
    if geom_3km.empty:
        geom_3km = bundle.catchment_geometries.drop_duplicates(subset=["store_id"])

    wkt_map = geom_3km.set_index("store_id")["geometry"].to_dict()

    inter_wkts = []
    for _, row in ov.iterrows():
        wkt_a = wkt_map.get(row["store_a_id"])
        wkt_b = wkt_map.get(row["store_b_id"])
        if wkt_a and wkt_b:
            inter_wkts.append(_compute_wkt_intersection(wkt_a, wkt_b))
        else:
            inter_wkts.append(None)

    ov["geometry"] = inter_wkts
    ov = ov[ov["geometry"].notna()].copy()

    keep_cols = [
        "store_a_id", "store_a_name", "store_b_id", "store_b_name",
        "distance_between_stores_km", "intersection_area_sq_km",
        "store_a_overlap_percentage", "store_b_overlap_percentage",
        "intersection_over_union", "overlap_category", "geometry",
    ]
    return ov[[c for c in keep_cols if c in ov.columns]].copy()


def prepare_cannibalization_risk_layer(bundle: DashboardDataBundle) -> pd.DataFrame:
    """Layer 7: Store-pair cannibalization risk arc links with coordinates and risk indicators."""
    if bundle.cannibalization_scores.empty or bundle.stores.empty:
        return pd.DataFrame()

    # Use unfiltered store coordinates if available, or filtered stores
    all_stores = bundle.stores[["store_id", "latitude", "longitude"]].drop_duplicates()
    coord_map = all_stores.set_index("store_id").to_dict(orient="index")

    df = bundle.cannibalization_scores.copy()
    # Keep high + medium risk pairs and top low risk pairs for clean map clarity unless filtered explicitly
    df["store_a_lat"] = df["store_a_id"].map(lambda sid: coord_map.get(sid, {}).get("latitude"))
    df["store_a_lon"] = df["store_a_id"].map(lambda sid: coord_map.get(sid, {}).get("longitude"))
    df["store_b_lat"] = df["store_b_id"].map(lambda sid: coord_map.get(sid, {}).get("latitude"))
    df["store_b_lon"] = df["store_b_id"].map(lambda sid: coord_map.get(sid, {}).get("longitude"))

    df = df.dropna(subset=["store_a_lat", "store_a_lon", "store_b_lat", "store_b_lon"]).copy()
    df["catchment_overlap_pct"] = df["overlap_score"].round(2)
    df["assessment_note"] = "Mobility-based potential cannibalization risk (not proven sales loss)"

    # Limit low-risk noise if showing full unfiltered network
    if len(df) > 100:
        priority = df[df["risk_tier"].isin(["High Risk", "Medium Risk"])]
        low_sample = df[df["risk_tier"] == "Low Risk"].head(30)
        df = pd.concat([priority, low_sample], ignore_index=True)

    keep_cols = [
        "store_a_id", "store_a_name", "store_a_lat", "store_a_lon",
        "store_b_id", "store_b_name", "store_b_lat", "store_b_lon",
        "distance_km", "catchment_overlap_pct", "shared_visitors",
        "jaccard_similarity", "cannibalization_risk_score",
        "risk_tier", "relationship_type", "assessment_note",
    ]
    return df[[c for c in keep_cols if c in df.columns]].copy()


def build_all_map_layers(bundle: DashboardDataBundle) -> Dict[str, pd.DataFrame]:
    """Build dictionary of all 7 named Kepler.gl layer DataFrames."""
    return {
        "retail_stores": prepare_retail_stores_layer(bundle),
        "gps_mobility_heatmap": prepare_gps_heatmap_layer(bundle),
        "footfall_hexagons": prepare_hexagon_layer(bundle),
        "commercial_zones": prepare_commercial_zones_layer(bundle),
        "store_catchments": prepare_store_catchments_layer(bundle),
        "catchment_overlap": prepare_catchment_overlap_layer(bundle),
        "cannibalization_risk": prepare_cannibalization_risk_layer(bundle),
    }
