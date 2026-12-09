"""
GeoPulse Dashboard Data Loader
==============================
Centralized, validated, and cached data integration layer for Phase 5.
Loads verified Phase 2, Phase 3, and Phase 4 analytical datasets with graceful
handling for missing/empty files and strict privacy aggregation (no individual
user trajectories or raw ping histories exposed to browser map layers).
"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import json
import sys
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.settings import PATHS
from dashboard.data.data_cache import get_cached
from dashboard.data.data_validator import validate_dataset, ValidationResult


def infer_region_from_store(store_name: str, zone_id: str = "") -> str:
    """Map store name / commercial zone to a clean Manhattan geographic sub-region."""
    text = f"{store_name} {zone_id}".lower()
    if "midtown" in text or "zn_001" in text:
        return "Midtown"
    if "union square" in text or "zn_003" in text:
        return "Union Square / Flatiron"
    if "upper east side" in text or "zn_005" in text:
        return "Upper East Side"
    if "soho" in text or "zn_002" in text:
        return "SoHo"
    if "financial district" in text or "zn_004" in text:
        return "Financial District"
    if "chelsea" in text or "zn_006" in text:
        return "Chelsea / Meatpacking"
    return "Manhattan Other"


def infer_region_from_zone(zone_id: str, zone_name: str = "") -> str:
    """Map commercial zone ID/name to geographic sub-region."""
    return infer_region_from_store(zone_name, zone_id)


@dataclass
class DashboardDataBundle:
    """Container holding all validated GeoPulse datasets and health metadata."""

    stores: pd.DataFrame = field(default_factory=pd.DataFrame)
    visits: pd.DataFrame = field(default_factory=pd.DataFrame)
    gps_aggregated: pd.DataFrame = field(default_factory=pd.DataFrame)
    zones: pd.DataFrame = field(default_factory=pd.DataFrame)
    zone_footfall: pd.DataFrame = field(default_factory=pd.DataFrame)
    store_footfall: pd.DataFrame = field(default_factory=pd.DataFrame)
    store_performance: pd.DataFrame = field(default_factory=pd.DataFrame)
    distance_catchment: pd.DataFrame = field(default_factory=pd.DataFrame)
    visitor_origin: pd.DataFrame = field(default_factory=pd.DataFrame)
    catchment_summary: pd.DataFrame = field(default_factory=pd.DataFrame)
    catchment_geometries: pd.DataFrame = field(default_factory=pd.DataFrame)
    catchment_overlap: pd.DataFrame = field(default_factory=pd.DataFrame)
    shared_visitors: pd.DataFrame = field(default_factory=pd.DataFrame)
    cannibalization_scores: pd.DataFrame = field(default_factory=pd.DataFrame)
    store_cannibalization_summary: pd.DataFrame = field(default_factory=pd.DataFrame)
    zones_geojson: Optional[Dict[str, Any]] = None
    catchment_geojson: Optional[Dict[str, Any]] = None
    validations: Dict[str, ValidationResult] = field(default_factory=dict)
    loaded_at: str = ""

    def missing_or_invalid_datasets(self) -> Dict[str, ValidationResult]:
        return {k: v for k, v in self.validations.items() if not v.is_valid}


def _safe_read_csv(path: Path, usecols=None) -> Optional[pd.DataFrame]:
    """Safely read CSV returning None if missing or malformed."""
    if not path.exists():
        return None
    try:
        return pd.read_csv(path, usecols=usecols)
    except Exception:
        return None


def _safe_read_json(path: Path) -> Optional[Dict[str, Any]]:
    """Safely read JSON returning None if missing or invalid."""
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _build_aggregated_gps_bins(gps_path: Path) -> tuple[pd.DataFrame, ValidationResult]:
    """
    Aggregate GPS mobility observations into ~11m spatial grid cells + date + hour
    WITHOUT loading user_id or location_id so individual trajectories are never exposed.
    """
    raw_df = _safe_read_csv(gps_path, usecols=["timestamp", "latitude", "longitude"])
    df, val = validate_dataset(
        raw_df,
        dataset_name="gps_aggregated",
        required_columns=["timestamp", "latitude", "longitude"],
        lat_col="latitude",
        lon_col="longitude",
    )
    if not val.is_valid:
        return pd.DataFrame(), val

    ts = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
    df = df[ts.notna()].copy()
    ts = ts[ts.notna()]

    df["obs_date"] = ts.dt.strftime("%Y-%m-%d")
    df["hour_of_day"] = ts.dt.hour
    df["lat_bin"] = df["latitude"].round(4)
    df["lon_bin"] = df["longitude"].round(4)

    agg_df = (
        df.groupby(["lat_bin", "lon_bin", "obs_date", "hour_of_day"], as_index=False)
        .size()
        .rename(columns={"lat_bin": "latitude", "lon_bin": "longitude", "size": "observation_count"})
    )
    agg_df["data_source"] = "Aggregated Mobility Observations (Not Confirmed Visits)"

    val.row_count = len(agg_df)
    val.message = f"Aggregated {len(df):,} observations into {len(agg_df):,} anonymous spatial bins."
    return agg_df, val


def load_dashboard_data(force_refresh: bool = False) -> DashboardDataBundle:
    """Load and validate all GeoPulse Phase 2-4 datasets into a unified bundle."""
    if not force_refresh:
        return get_cached("geopulse_dashboard_bundle", lambda: _load_bundle_uncached(), ttl_seconds=300)
    return _load_bundle_uncached()


def _load_bundle_uncached() -> DashboardDataBundle:
    processed = PATHS["data_processed"]
    reference = PATHS["data_reference"]
    marts = processed / "marts"
    validations: Dict[str, ValidationResult] = {}

    # 1. Stores (zone-mapped metadata, active stores only for primary analytics)
    raw_stores = _safe_read_csv(processed / "store_zone_mapping.csv")
    stores_df, validations["stores"] = validate_dataset(
        raw_stores,
        "stores",
        ["store_id", "store_name", "store_category", "latitude", "longitude", "store_status", "zone_id", "zone_name"],
        lat_col="latitude",
        lon_col="longitude",
    )
    if validations["stores"].is_valid:
        stores_df = stores_df[stores_df["store_status"] == "active"].drop_duplicates(subset=["store_id"]).copy()
        stores_df["region"] = stores_df.apply(
            lambda r: infer_region_from_store(r["store_name"], r["zone_id"]), axis=1
        )
        validations["stores"].row_count = len(stores_df)

    # 2. Store footfall mart
    raw_sf = _safe_read_csv(marts / "mart_store_footfall.csv")
    store_footfall_df, validations["store_footfall"] = validate_dataset(
        raw_sf,
        "store_footfall",
        ["store_id", "store_name", "store_category", "zone_id", "zone_name", "total_visits", "unique_visitors", "avg_dwell_time_minutes", "repeat_visit_rate_pct"],
    )

    # 3. Store performance mart
    raw_sp = _safe_read_csv(marts / "mart_store_performance.csv")
    store_perf_df, validations["store_performance"] = validate_dataset(
        raw_sp,
        "store_performance",
        ["store_id", "store_name", "store_category", "total_footfall", "unique_visitors", "peak_hour", "portfolio_rank"],
    )

    # 4. Visits (visit_zone_mapping preserves exact 1-to-1 detected visits with real dates & zones)
    raw_visits = _safe_read_csv(
        processed / "visit_zone_mapping.csv",
        usecols=[
            "visit_id", "user_id", "store_id", "store_name", "store_category",
            "zone_id", "zone_name", "arrival_time", "departure_time",
            "dwell_time_minutes", "observation_count", "min_distance_km", "visit_date", "is_within_zone",
        ],
    )
    visits_df, validations["visits"] = validate_dataset(
        raw_visits,
        "visits",
        ["visit_id", "user_id", "store_id", "arrival_time", "dwell_time_minutes", "visit_date", "zone_id"],
    )
    if validations["visits"].is_valid:
        visits_df = visits_df.drop_duplicates(subset=["visit_id"]).copy()
        ts = pd.to_datetime(visits_df["arrival_time"], errors="coerce", utc=True)
        visits_df["hour_of_day"] = ts.dt.hour
        visits_df["day_of_week"] = ts.dt.day_name()
        visits_df["is_weekend"] = ts.dt.day_of_week >= 5
        visits_df["region"] = visits_df.apply(
            lambda r: infer_region_from_store(r["store_name"], r["zone_id"]), axis=1
        )
        if validations["stores"].is_valid:
            coords = stores_df[["store_id", "latitude", "longitude"]]
            visits_df = visits_df.merge(coords, on="store_id", how="left")

    # 5. Aggregated GPS spatial density bins (privacy-preserving)
    gps_agg_df, validations["gps_aggregated"] = _build_aggregated_gps_bins(processed / "cleaned_gps_mobility.csv")

    # 6. Commercial zones & Zone footfall mart
    raw_zones = _safe_read_csv(reference / "commercial_zones.csv")
    zones_df, validations["zones"] = validate_dataset(
        raw_zones,
        "zones",
        ["zone_id", "zone_name", "zone_type", "geometry", "area_sq_km"],
        geom_col="geometry",
    )
    if validations["zones"].is_valid:
        zones_df["region"] = zones_df.apply(lambda r: infer_region_from_zone(r["zone_id"], r["zone_name"]), axis=1)

    raw_zf = _safe_read_csv(marts / "mart_zone_footfall.csv")
    zone_footfall_df, validations["zone_footfall"] = validate_dataset(
        raw_zf,
        "zone_footfall",
        ["zone_id", "zone_name", "zone_type", "area_sq_km", "store_count", "total_zone_visits", "unique_visitors", "visits_per_sq_km"],
    )

    # 7. Catchment datasets
    raw_dc = _safe_read_csv(processed / "distance_based_catchment.csv")
    dist_catch_df, validations["distance_catchment"] = validate_dataset(
        raw_dc,
        "distance_catchment",
        ["store_id", "store_name", "store_category", "distance_band", "unique_visitors", "total_visits", "visitor_percentage"],
    )

    raw_vo = _safe_read_csv(processed / "visitor_origin_catchment.csv")
    vis_orig_df, validations["visitor_origin"] = validate_dataset(
        raw_vo,
        "visitor_origin",
        ["store_id", "store_name", "origin_zone_id", "origin_zone_name", "unique_visitors", "visitor_percentage"],
    )

    raw_cs = _safe_read_csv(processed / "store_catchment_summary.csv")
    catch_sum_df, validations["catchment_summary"] = validate_dataset(
        raw_cs,
        "catchment_summary",
        ["store_id", "store_name", "store_category", "total_unique_visitors", "catchment_profile_type"],
    )

    raw_cg = _safe_read_csv(processed / "store_catchment_geometries" / "store_catchment_geometries.csv")
    catch_geom_df, validations["catchment_geometries"] = validate_dataset(
        raw_cg,
        "catchment_geometries",
        ["store_id", "store_name", "store_category", "catchment_tier", "radius_km", "area_sq_km", "geometry"],
        geom_col="geometry",
    )

    raw_co = _safe_read_csv(processed / "catchment_overlap.csv")
    catch_ov_df, validations["catchment_overlap"] = validate_dataset(
        raw_co,
        "catchment_overlap",
        [
            "store_a_id", "store_a_name", "store_b_id", "store_b_name",
            "distance_between_stores_km", "intersection_area_sq_km",
            "store_a_overlap_percentage", "store_b_overlap_percentage", "intersection_over_union",
        ],
    )

    # 8. Cannibalization datasets
    raw_sv = _safe_read_csv(processed / "shared_visitor_analysis.csv")
    shared_vis_df, validations["shared_visitors"] = validate_dataset(
        raw_sv,
        "shared_visitors",
        ["store_a_id", "store_b_id", "shared_visitors", "jaccard_similarity"],
    )

    raw_rs = _safe_read_csv(processed / "cannibalization_risk_scores.csv")
    risk_df, validations["cannibalization_scores"] = validate_dataset(
        raw_rs,
        "cannibalization_scores",
        [
            "store_a_id", "store_a_name", "store_a_category", "store_b_id", "store_b_name",
            "store_b_category", "distance_km", "shared_visitors", "jaccard_similarity",
            "overlap_score", "shared_visitor_score", "proximity_score", "jaccard_score",
            "zone_score", "cannibalization_risk_score", "risk_tier", "relationship_type",
        ],
    )

    raw_srs = _safe_read_csv(processed / "store_cannibalization_summary.csv")
    store_risk_df, validations["store_cannibalization_summary"] = validate_dataset(
        raw_srs,
        "store_cannibalization_summary",
        [
            "store_id", "store_name", "store_category", "high_risk_pair_count",
            "medium_risk_pair_count", "low_risk_pair_count",
            "max_cannibalization_risk_score", "overall_store_vulnerability",
        ],
    )

    # Enrich stores DataFrame with catchment profile & footfall metrics for unified filtering
    if validations["stores"].is_valid:
        if validations["store_footfall"].is_valid:
            sf_cols = store_footfall_df[["store_id", "total_visits", "unique_visitors", "avg_dwell_time_minutes", "repeat_visit_rate_pct", "store_footfall_rank"]]
            stores_df = stores_df.merge(sf_cols, on="store_id", how="left")
        if validations["catchment_summary"].is_valid:
            cs_cols = catch_sum_df[["store_id", "catchment_profile_type", "avg_visitor_distance_km", "dominant_origin_zone_name"]]
            stores_df = stores_df.merge(cs_cols, on="store_id", how="left")
        if validations["store_cannibalization_summary"].is_valid:
            srs_cols = store_risk_df[["store_id", "max_cannibalization_risk_score", "overall_store_vulnerability"]]
            stores_df = stores_df.merge(srs_cols, on="store_id", how="left")

    zones_gj = _safe_read_json(reference / "commercial_zones.geojson")
    catch_gj = _safe_read_json(processed / "store_catchment_geometries" / "store_catchment_geometries.geojson")

    return DashboardDataBundle(
        stores=stores_df,
        visits=visits_df,
        gps_aggregated=gps_agg_df,
        zones=zones_df,
        zone_footfall=zone_footfall_df,
        store_footfall=store_footfall_df,
        store_performance=store_perf_df,
        distance_catchment=dist_catch_df,
        visitor_origin=vis_orig_df,
        catchment_summary=catch_sum_df,
        catchment_geometries=catch_geom_df,
        catchment_overlap=catch_ov_df,
        shared_visitors=shared_vis_df,
        cannibalization_scores=risk_df,
        store_cannibalization_summary=store_risk_df,
        zones_geojson=zones_gj,
        catchment_geojson=catch_gj,
        validations=validations,
        loaded_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )
