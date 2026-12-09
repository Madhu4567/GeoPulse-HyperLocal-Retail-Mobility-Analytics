# GeoPulse — Testing Report

> **Document:** Comprehensive Automated & Integration Testing Report  
> **Project:** GeoPulse — Hyper-Local Retail Mobility Analytics  
> **Test Runner:** Python `unittest` (`& 'c:\Users\yash\geoplus\.venv\Scripts\python.exe' -m unittest discover -s tests -v`)  
> **Last Executed:** December 9, 2026  
> **Overall Result:** ✅ **57 / 57 PASSED (100% Pass Rate in 15.361s)**

---

## 1. Test Suite Summary by Phase & Module

| Test File | Phase | Tests | Status | Verified Coverage |
|---|---|---:|---|---|
| `tests/test_project_scaffold.py` | Phase 1 | 1 | ✅ PASSED | Expected project folders exist |
| `tests/test_generation.py` | Phase 2 | 2 | ✅ PASSED | GPS & store generation bounds and anomaly injection |
| `tests/test_cleaning.py` | Phase 2 | 2 | ✅ PASSED | GPS & store cleaners filter invalid coordinates, nulls, categories |
| `tests/test_haversine.py` | Phase 2 | 5 | ✅ PASSED | Scalar & vectorized Haversine, Empire-Times Sq, London-Paris, NaN handling |
| `tests/test_nearest_store.py` | Phase 2 | 1 | ✅ PASSED | Nearest store mapping & threshold logic |
| `tests/test_visit_detection.py` | Phase 2 | 1 | ✅ PASSED | Spatiotemporal dwell clustering ($\le 50\text{m}$, $\ge 5\text{ min}$) |
| `tests/test_sedona.py` | Phase 2 | 1 | ✅ PASSED | Spatial proximity join & Haversine consistency |
| `tests/test_commercial_zoning.py` | Phase 3 | 5 | ✅ PASSED | Geodesic polygon areas, point-in-polygon, unmatched stores, 1:1 visit grain |
| `tests/test_dbt_analytics.py` | Phase 3 | 5 | ✅ PASSED | 14 dbt SQL models execute, 4 custom assertions (`0` failures), mart grains & ranks |
| `tests/test_catchment.py` | Phase 4 | 4 | ✅ PASSED | Distance band assignment, origin attribution, 26-store catchment summary |
| `tests/test_catchment_geometry.py` | Phase 4 | 2 | ✅ PASSED | 36-vertex WGS84 circle polygons & GeoJSON (`78` rings) |
| `tests/test_overlap.py` | Phase 4 | 4 | ✅ PASSED | Circular lens intersection math & `catchment_overlap.csv` (`325` pairs) |
| `tests/test_shared_visitors.py` | Phase 4 | 1 | ✅ PASSED | Shared patron counts, overlap rates & Jaccard index |
| `tests/test_cannibalization.py` | Phase 4 | 3 | ✅ PASSED | Deduplicated pairs (`325`), risk scoring bounds, store vulnerability summaries |
| `tests/test_dashboard_data.py` | Phase 5 | 4 | ✅ PASSED | All 15 datasets valid, zero `user_id` leakage, KPI parity, missing/invalid input guards |
| `tests/test_dashboard_filters.py` | Phase 5 | 7 | ✅ PASSED | Date, Store, Category, Zone, Catchment Profile/Rings, Risk Tier, Region filters |
| `tests/test_dashboard_maps.py` | Phase 5 | 3 | ✅ PASSED | 7 Kepler.gl layers non-empty, tooltip schemas, standalone HTML export |
| `tests/test_dashboard_app.py` | Phase 5 | 2 | ✅ PASSED | 11 Plotly figures valid + Streamlit `AppTest` across all 5 sections |
| `tests/test_airflow_pipeline.py` | Phase 6 | 4 | ✅ PASSED | DAG AST & 11-task dependency chain, fail-fast gates, tasks 6/10/11, E2E JSON report |
| **Total** | **Phases 1–6** | **57** | **100% PASS** | **0 failures, 0 errors, 0 skipped** |

---

## 2. End-to-End & Live Verification Checks

1. **End-to-End Local Pipeline (`airflow/run_local_pipeline.py`):** Passed `11 / 11` tasks in `74.39s` (`data/quality/pipeline_execution_report.json`).
2. **dbt SQL Assertions (`dbt_geopulse/tests/*.sql`):** `4 / 4` custom SQL tests (`assert_no_future_visits`, `assert_positive_dwell_time`, `assert_valid_store_references`, `assert_visit_grain_uniqueness`) passed with `0` failing rows.
3. **Fail-Fast Gate Validation:** Verified `_assert_csv_valid` raises `FileNotFoundError` on missing files and `ValueError` on empty CSVs.

---

## 3. Known Testing Limitations & Environment Notes
- **Sandbox Restriction for `AppTest`:** Streamlit `AppTest` stalls inside restricted Windows sandbox mode due to internal IPC/thread checks; running in standard Windows Python (or `BypassSandbox: true`) passes all 57 tests cleanly in `15.36s`.
- **Blocked External Integrations:** Live Snowflake cloud connectivity and native Linux Apache Airflow daemon scheduling are untested locally due to missing external credentials / Windows OS constraint and are documented honestly as `BLOCKED` / Docker-only.
- **Browser DevTools Capture:** Automated Chrome screenshot capture did not run because Chrome remote debugging (`DevToolsActivePort`) was inactive in the user session.
