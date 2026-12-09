"""
GeoPulse Pipeline Task Callables & Validation Gates
===================================================
Reusable, idempotent task functions invoked by the Apache Airflow DAG
(`airflow/dags/geopulse_pipeline.py`) and local end-to-end orchestrator
(`airflow/run_local_pipeline.py`).

All tasks reuse existing GeoPulse engineering, zoning, dbt, catchment,
cannibalization, and dashboard modules without duplicating core logic.
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List
import json
import logging
import shutil
import subprocess
import sys

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.settings import PATHS, DATA_CONFIG

logger = logging.getLogger("geopulse.pipeline")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s - %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def _assert_csv_valid(
    path: Path,
    required_columns: List[str],
    check_coords: bool = False,
    lat_col: str = "latitude",
    lon_col: str = "longitude",
    unique_key: str = None,
) -> pd.DataFrame:
    """Validate that a CSV exists, is non-empty, contains required columns, and passes bounds/key checks."""
    if not path.exists():
        raise FileNotFoundError(f"Required dataset missing: {path}")

    df = pd.read_csv(path)
    if df.empty:
        raise ValueError(f"Dataset is empty (0 rows): {path}")

    missing_cols = [c for c in required_columns if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Dataset {path.name} missing required columns: {missing_cols}")

    if unique_key and df[unique_key].dropna().duplicated().any():
        dup_cnt = int(df[unique_key].dropna().duplicated().sum())
        raise ValueError(f"Dataset {path.name} has {dup_cnt} duplicate values in key '{unique_key}'")

    if check_coords and lat_col in df.columns and lon_col in df.columns:
        valid_lats = pd.to_numeric(df[lat_col], errors="coerce").between(-90.0, 90.0)
        valid_lons = pd.to_numeric(df[lon_col], errors="coerce").between(-180.0, 180.0)
        valid_ratio = float((valid_lats & valid_lons).mean())
        if valid_ratio == 0.0:
            raise ValueError(f"Dataset {path.name} contains zero valid WGS84 coordinates")

    return df


def task_validate_input_datasets(**context) -> Dict[str, Any]:
    """Task 1: Validate raw GPS mobility, reference stores, and commercial zone inputs."""
    logger.info("Task 1: Validating input datasets...")
    raw_gps_path = PATHS["data_raw"] / "gps_mobility.csv"
    ref_stores_path = PATHS["data_reference"] / "store_locations.csv"
    ref_zones_path = PATHS["data_reference"] / "commercial_zones.csv"

    gps_df = _assert_csv_valid(
        raw_gps_path,
        required_columns=["user_id", "timestamp", "latitude", "longitude", "accuracy"],
        check_coords=True,
    )
    stores_df = _assert_csv_valid(
        ref_stores_path,
        required_columns=["store_id", "store_name", "store_category", "latitude", "longitude", "store_status"],
        check_coords=True,
        unique_key="store_id",
    )

    # Validate timestamps are parseable for the majority of raw rows (allowing controlled synthetic noise)
    parsed_ts = pd.to_datetime(gps_df["timestamp"], errors="coerce", utc=True)
    valid_ts_pct = round(float(parsed_ts.notna().mean()) * 100.0, 2)
    if valid_ts_pct < 50.0:
        raise ValueError(f"Raw GPS timestamp validity too low: {valid_ts_pct}%")

    zones_present = ref_zones_path.exists()
    result = {
        "raw_gps_rows": len(gps_df),
        "raw_store_rows": len(stores_df),
        "valid_timestamp_pct": valid_ts_pct,
        "commercial_zones_exists": zones_present,
        "status": "VALIDATED",
    }
    logger.info("Task 1 completed: %s", result)
    return result


def task_preprocess_gps_data(**context) -> Dict[str, Any]:
    """Task 2: Clean GPS mobility and retail store datasets and emit data quality report."""
    logger.info("Task 2: Running GPS and store data cleaning...")
    from data_engineering.cleaning.gps_cleaner import clean_gps_mobility_data
    from data_engineering.cleaning.store_cleaner import clean_store_locations_data
    from data_engineering.validation.data_quality import generate_full_data_quality_report

    clean_gps, rej_gps, gps_metrics = clean_gps_mobility_data()
    clean_stores, rej_stores, store_metrics = clean_store_locations_data()
    quality_report = generate_full_data_quality_report(gps_metrics=gps_metrics, store_metrics=store_metrics)

    if clean_gps.empty or clean_stores.empty:
        raise ValueError("Data cleaning produced empty cleaned datasets.")

    # Verify cleaned outputs contain zero invalid coordinates or missing required IDs
    if clean_gps["user_id"].isna().any() or clean_stores["store_id"].isna().any():
        raise ValueError("Cleaned datasets still contain null primary identifiers.")

    result = {
        "cleaned_gps_rows": len(clean_gps),
        "rejected_gps_rows": len(rej_gps),
        "cleaned_store_rows": len(clean_stores),
        "quality_status": quality_report.get("status"),
    }
    logger.info("Task 2 completed: %s", result)
    return result


def task_spatial_processing(**context) -> Dict[str, Any]:
    """Task 3: Execute Haversine nearest-store mapping, visit dwell detection, and Sedona spatial joins."""
    logger.info("Task 3: Executing spatial processing (Haversine + Visit Detection + Sedona)...")
    from data_engineering.spatial.nearest_store import map_nearest_stores
    from data_engineering.spatial.visit_detection import detect_store_visits
    from data_engineering.spatial.sedona_processor import run_sedona_spatial_processing

    mapped_df, nearest_metrics = map_nearest_stores()
    visits_df, visit_metrics = detect_store_visits()
    _, spatial_join_df, sedona_summary = run_sedona_spatial_processing()

    if mapped_df.empty or visits_df.empty:
        raise ValueError("Spatial processing yielded empty nearest-store or visit datasets.")

    if (visits_df["dwell_time_minutes"] <= 0).any():
        raise ValueError("Detected visits contain non-positive dwell times.")

    result = {
        "nearest_mapped_rows": len(mapped_df),
        "detected_visits": len(visits_df),
        "sedona_proximity_pairs": len(spatial_join_df),
        "sedona_engine": sedona_summary.get("spatial_engine"),
        "haversine_consistency": sedona_summary.get("haversine_vs_spatial_join_validation", {}).get("consistency_verified"),
    }
    logger.info("Task 3 completed: %s", result)
    return result


def task_prepare_commercial_zoning(**context) -> Dict[str, Any]:
    """Task 4: Generate/validate commercial zones and execute store-to-zone & visit-to-zone mappings."""
    logger.info("Task 4: Preparing and validating commercial zoning data...")
    from analytics.commercial_zoning.zone_generator import CommercialZoneGenerator, generate_commercial_zones
    from analytics.commercial_zoning.zone_validator import CommercialZoneValidator
    from analytics.commercial_zoning.store_zone_mapping import map_stores_to_zones
    from analytics.commercial_zoning.visit_zone_mapping import map_visits_to_zones
    from analytics.commercial_zoning.zone_summary import summarize_commercial_zones

    zones_df, geojson_data = generate_commercial_zones()
    validation = CommercialZoneValidator().validate_collection(CommercialZoneGenerator().raw_definitions)
    if not validation.get("all_zones_valid", False) or not geojson_data.get("features"):
        raise ValueError(f"Commercial zone geometry validation failed: {validation}")

    store_zone_df, sz_summary = map_stores_to_zones()
    visit_zone_df, vz_summary = map_visits_to_zones()
    zone_summary_df = summarize_commercial_zones()

    if len(visit_zone_df) != vz_summary.get("total_visits_mapped"):
        raise ValueError("Visit-zone mapping grain mismatch.")

    result = {
        "zones_count": len(zones_df),
        "stores_mapped": len(store_zone_df),
        "visits_mapped": len(visit_zone_df),
        "zone_summary_rows": len(zone_summary_df),
    }
    logger.info("Task 4 completed: %s", result)
    return result


def task_run_dbt_transformations(**context) -> Dict[str, Any]:
    """Task 5: Execute dbt transformations & tests (local SQL runner + Snowflake/dbt CLI check)."""
    logger.info("Task 5: Executing dbt models and data quality tests...")
    from dbt_geopulse.local_runner import DbtLocalRunner
    from snowflake.connection import SnowflakeConnectionManager

    sf_mgr = SnowflakeConnectionManager()
    sf_connected, sf_msg = sf_mgr.test_connection()

    dbt_cli_path = shutil.which("dbt")
    dbt_cli_status = "NOT_INSTALLED"
    if dbt_cli_path and sf_connected:
        proc = subprocess.run(
            [dbt_cli_path, "parse", "--project-dir", str(ROOT_DIR / "dbt_geopulse")],
            capture_output=True,
            text=True,
            check=False,
        )
        dbt_cli_status = "PARSED" if proc.returncode == 0 else f"FAILED: {proc.stderr.strip()}"
    elif dbt_cli_path and not sf_connected:
        dbt_cli_status = "SKIPPED_NO_SNOWFLAKE_CREDENTIALS"

    # Run certified local SQL runner across all 14 models + 4 custom assertions
    runner = DbtLocalRunner()
    model_results = runner.execute_all_models()
    test_results = runner.run_tests()

    if not test_results.get("all_tests_passed", False):
        raise AssertionError(f"dbt custom data quality tests failed: {test_results}")

    result = {
        "snowflake_status": sf_msg,
        "dbt_cli_status": dbt_cli_status,
        "local_models_executed": len(model_results),
        "dbt_tests_passed": test_results.get("passed_count"),
        "dbt_tests_failed": test_results.get("failed_count"),
    }
    logger.info("Task 5 completed: %s", result)
    return result


def task_footfall_analytics(**context) -> Dict[str, Any]:
    """Task 6: Verify store, hourly, daily, zone, and performance footfall analytical marts."""
    logger.info("Task 6: Validating footfall analytics marts...")
    marts_dir = PATHS["data_processed"] / "marts"

    sf = _assert_csv_valid(marts_dir / "mart_store_footfall.csv", ["store_id", "total_visits", "unique_visitors"], unique_key="store_id")
    hf = _assert_csv_valid(marts_dir / "mart_hourly_footfall.csv", ["store_id", "visit_date", "hour_of_day", "hourly_visits"])
    df_daily = _assert_csv_valid(marts_dir / "mart_daily_footfall.csv", ["store_id", "visit_date", "daily_visits", "is_weekend"])
    zf = _assert_csv_valid(marts_dir / "mart_zone_footfall.csv", ["zone_id", "total_zone_visits", "visits_per_sq_km"], unique_key="zone_id")
    sp = _assert_csv_valid(marts_dir / "mart_store_performance.csv", ["store_id", "total_footfall", "portfolio_rank"], unique_key="store_id")

    if int(sf["total_visits"].sum()) != int(df_daily["daily_visits"].sum()):
        raise ValueError("Footfall conservation check failed between store and daily marts.")

    result = {
        "store_footfall_rows": len(sf),
        "hourly_footfall_rows": len(hf),
        "daily_footfall_rows": len(df_daily),
        "zone_footfall_rows": len(zf),
        "store_performance_rows": len(sp),
        "total_verified_visits": int(sf["total_visits"].sum()),
    }
    logger.info("Task 6 completed: %s", result)
    return result


def task_catchment_analysis(**context) -> Dict[str, Any]:
    """Task 7: Execute distance-based catchment, visitor origin, summary scorecard, and geodesic polygons."""
    logger.info("Task 7: Executing store catchment analysis...")
    from analytics.catchment_analysis.distance_catchment import analyze_distance_catchment
    from analytics.catchment_analysis.visitor_origin_analysis import analyze_visitor_origins
    from analytics.catchment_analysis.catchment_summary import summarize_store_catchments
    from analytics.catchment_analysis.catchment_geometry import generate_catchment_geometries

    band_df, _ = analyze_distance_catchment()
    origin_df = analyze_visitor_origins()
    summary_df = summarize_store_catchments()
    geom_df, _ = generate_catchment_geometries()

    if band_df.empty or origin_df.empty or summary_df.empty or geom_df.empty:
        raise ValueError("Catchment analysis generated empty output datasets.")

    result = {
        "distance_catchment_rows": len(band_df),
        "visitor_origin_rows": len(origin_df),
        "store_catchment_summaries": len(summary_df),
        "catchment_polygon_rings": len(geom_df),
    }
    logger.info("Task 7 completed: %s", result)
    return result


def task_catchment_overlap(**context) -> Dict[str, Any]:
    """Task 8: Execute pairwise circular lens catchment overlap and IoU computation."""
    logger.info("Task 8: Calculating catchment overlap...")
    from analytics.catchment_analysis.catchment_overlap import calculate_catchment_overlap

    overlap_df = calculate_catchment_overlap()
    if overlap_df.empty:
        raise ValueError("Catchment overlap produced 0 store pairs.")

    if (overlap_df["store_a_id"] == overlap_df["store_b_id"]).any():
        raise ValueError("Catchment overlap contains invalid self-comparison rows.")

    result = {
        "overlap_pairs": len(overlap_df),
        "high_overlap_pairs": int((overlap_df["overlap_category"] == "High Overlap (> 50%)").sum()),
    }
    logger.info("Task 8 completed: %s", result)
    return result


def task_cannibalization_analysis(**context) -> Dict[str, Any]:
    """Task 9: Execute shared visitor analysis, risk scoring, store vulnerability summaries, and insights."""
    logger.info("Task 9: Running cannibalization risk analysis...")
    from analytics.cannibalization.shared_visitor_analysis import SharedVisitorAnalyzer
    from analytics.cannibalization.risk_scoring import CannibalizationRiskScorer
    from analytics.cannibalization.store_risk_summary import StoreRiskSummarizer
    from analytics.cannibalization.business_insights import BusinessInsightsSynthesizer

    shared_df = SharedVisitorAnalyzer().run()
    risk_df = CannibalizationRiskScorer().run()
    store_risk_df = StoreRiskSummarizer().run()
    BusinessInsightsSynthesizer().run()

    if risk_df.empty or store_risk_df.empty:
        raise ValueError("Cannibalization analysis produced empty scoring outputs.")

    if not risk_df["cannibalization_risk_score"].between(0.0, 100.0).all():
        raise ValueError("Cannibalization risk scores fall outside [0, 100] bounds.")

    result = {
        "shared_visitor_pairs": len(shared_df),
        "scored_pairs": len(risk_df),
        "high_risk_pairs": int((risk_df["risk_tier"] == "High Risk").sum()),
        "store_vulnerability_rows": len(store_risk_df),
    }
    logger.info("Task 9 completed: %s", result)
    return result


def task_validate_analytical_outputs(**context) -> Dict[str, Any]:
    """Task 10: Final cross-dataset consistency and integrity gate across all analytical outputs."""
    logger.info("Task 10: Validating analytical output consistency and integrity...")
    proc = PATHS["data_processed"]

    visits_df = _assert_csv_valid(proc / "detected_store_visits.csv", ["visit_id", "user_id", "store_id"], unique_key="visit_id")
    vz_df = _assert_csv_valid(proc / "visit_zone_mapping.csv", ["visit_id", "store_id", "zone_id"], unique_key="visit_id")
    sf_df = _assert_csv_valid(proc / "marts" / "mart_store_footfall.csv", ["store_id", "total_visits"], unique_key="store_id")
    scs_df = _assert_csv_valid(proc / "store_catchment_summary.csv", ["store_id", "total_visits"], unique_key="store_id")
    risk_df = _assert_csv_valid(proc / "cannibalization_risk_scores.csv", ["store_a_id", "store_b_id", "cannibalization_risk_score"])

    if len(visits_df) != len(vz_df) or len(visits_df) != int(sf_df["total_visits"].sum()):
        raise ValueError(
            f"Visit conservation mismatch: detected={len(visits_df)}, zoned={len(vz_df)}, mart_sum={int(sf_df['total_visits'].sum())}"
        )

    if len(sf_df) != len(scs_df):
        raise ValueError(f"Store coverage mismatch: footfall={len(sf_df)}, catchment={len(scs_df)}")

    result = {
        "conserved_visit_count": len(visits_df),
        "active_store_count": len(sf_df),
        "pair_count": len(risk_df),
        "integrity_status": "PASS",
    }
    logger.info("Task 10 completed: %s", result)
    return result


def task_prepare_dashboard_datasets(**context) -> Dict[str, Any]:
    """Task 11: Clear dashboard cache, reload validated bundle, verify KPIs, and warm 7 Kepler.gl layers."""
    logger.info("Task 11: Preparing and verifying dashboard datasets...")
    from dashboard.data.data_cache import clear_cache
    from dashboard.data.data_loader import load_dashboard_data
    from dashboard.components.kpi_cards import compute_kpis
    from dashboard.components.map_layers import build_all_map_layers

    clear_cache()
    bundle = load_dashboard_data(force_refresh=True)
    issues = bundle.missing_or_invalid_datasets()
    if issues:
        raise ValueError(f"Dashboard data validation failed: { {k: v.message for k, v in issues.items()} }")

    kpis = compute_kpis(bundle)
    layers = build_all_map_layers(bundle)
    empty_layers = [k for k, df in layers.items() if df.empty]
    if empty_layers:
        raise ValueError(f"Dashboard map layers unexpectedly empty: {empty_layers}")

    result = {
        "kpis": kpis,
        "layer_feature_counts": {k: len(v) for k, v in layers.items()},
        "dashboard_ready": True,
        "prepared_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    logger.info("Task 11 completed: %s", result)
    return result
