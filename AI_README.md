# GeoPulse AI Project Memory

> **Notice:** This file serves as the permanent external memory, development context, and state tracker for AI agents collaborating on the **GeoPulse – Hyper-Local Retail Mobility Analytics** platform. Every AI session MUST read this file before beginning work and update it before completing a session.

---

## 1. Project Overview
- **Project Name:** GeoPulse – Hyper-Local Retail Mobility Analytics
- **Project Objective:** Convert anonymized synthetic GPS mobility streams, retail store locations, and commercial zoning geometries into actionable business insights regarding footfall, catchment basins, territory overlap, and cannibalization.
- **Business Problem:** Retailers lack transparent, hyper-local intelligence to measure true store catchment boundaries, understand visitor dwell behavior, prevent self-cannibalization between nearby franchise stores, and identify high-potential expansion zones.
- **Target Users:** Retail portfolio strategists, franchise planners, commercial real estate developers, and marketing analysts.
- **Expected Outcomes:** Cleaned mobility datasets, Haversine nearest-store proximity mapping, visit candidate dwell detection, commercial zoning point-in-polygon containment, dbt analytical marts, catchment buffers, cannibalization risk scorecards, and interactive Kepler.gl dashboards.

---

## 2. Technology Stack

| Technology | Purpose | Module | Version / Target |
|---|---|---|---|
| **Python** | Primary development language & pipeline logic | Cross-Module | 3.12 (via codex runtime) |
| **Pandas** | Tabular cleaning, manipulation, and transformations | Module 1–4 | 3.0.1 |
| **NumPy** | Vectorized mathematical operations & Haversine | Module 1–4 | 2.3.5 |
| **Haversine** | Great-circle geographic distance calculations | Module 1–4 | Custom vectorized engine |
| **Spatial / Geodesic Engine** | Geodesic polygon area ($km^2$), circular lens intersection, ray-casting point-in-polygon | Module 2 & 4 | Custom spherical excess engine |
| **Apache Sedona / Spatial Engine** | Spatial joins, point geometry & radius joins | Module 1 | Dual-mode: Sedona ready + Local Fallback |
| **Snowflake** | Cloud Data Warehouse (RAW, STAGING, PROCESSED, ANALYTICS) | Module 1 & 2 | DDL schemas & loaders ready |
| **dbt (dbt-snowflake)** | In-warehouse SQL transformations (Staging, Int, Marts) | Module 2 | 14 ANSI models + local execution runner |
| **Catchment Engine** | Distance bands, origin attribution, geodesic buffers, lens overlap | Module 4 | Custom analytical engine |
| **Cannibalization Engine** | Shared visitors, Jaccard similarity, multi-factor risk scoring | Module 4 | Custom multi-indicator engine |
| **Kepler.gl** | WebGL geospatial map rendering | Module 4/5 | Ready for visualization |
| **Plotly** | Time-series, hourly distribution & footfall metrics | Module 4/5 | Ready for visualization |
| **unittest / pytest** | Automated test suite | Cross-Module | 37/37 passing tests (100% pass rate in 0.35s) |

---

## 3. Project Architecture
The platform operates on an **8-Layer Architecture**:
1. **Data Source Layer:** Synthetic GPS mobility (`data/raw/gps_mobility.csv`), retail store locations (`data/reference/store_locations.csv`), commercial zones (`data/reference/commercial_zones.csv`).
2. **Data Engineering Layer:** `data_engineering/cleaning/gps_cleaner.py` and `store_cleaner.py` routing invalid rows to `data/rejected/`.
3. **Spatial Processing Layer:** Vectorized Haversine distance (`data_engineering/spatial/haversine.py`), nearest-store mapping (`nearest_store.py`), visit dwell time detection (`visit_detection.py`), Apache Sedona / spatial join engine (`sedona_processor.py`).
4. **Commercial Zoning Layer:** Point-in-polygon spatial containment join (`analytics/commercial_zoning/store_zone_mapping.py`), visit-to-zone mapping (`visit_zone_mapping.py`), and zone vitality summarization (`zone_summary.py`).
5. **Data Warehouse Layer:** Snowflake (`GEOPULSE_DB`) schemas: `RAW`, `STAGING`, `PROCESSED`, and `ANALYTICS`. Connection and loaders in `snowflake/`.
6. **dbt Transformation Layer:** 14 models structured as `staging/` (standardize/typecast), `intermediate/` (enrich/time dimensions), and `marts/` (business marts: store footfall, hourly patterns, daily performance, zone vitality, scorecards).
7. **Catchment & Cannibalization Layer:** Store catchment profiling, geodesic buffer polygons (WGS84), circular lens intersection area/IoU, co-visitation matrix, and composite cannibalization risk scoring.
8. **Dashboard & Orchestration Layer:** Kepler.gl interactive map views + Plotly charts; Apache Airflow DAGs (Phase 5).

---

## 4. Repository Structure

```text
c:\Users\yash\geoplus\
├── data/
│   ├── raw/                  # gps_mobility.csv (25,152 rows), gps_generation_summary.json
│   ├── reference/            # store_locations.csv (30 stores), commercial_zones.csv (6 zones), commercial_zones.geojson
│   ├── processed/            # cleaned_gps_mobility.csv (22,991 rows), cleaned_store_locations.csv (30 rows),
│   │                         # nearest_store_mapping.csv (22,991 rows), detected_store_visits.csv (3,487 rows),
│   │                         # store_zone_mapping.csv (30 rows), visit_zone_mapping.csv (3,487 rows),
│   │                         # commercial_zone_summary.csv (6 zones),
│   │                         # distance_based_catchment.csv (87 band slices),
│   │                         # visitor_origin_catchment.csv (143 origin-store pairs),
│   │                         # store_catchment_summary.csv (26 stores),
│   │                         # store_catchment_geometries/ (store_catchment_geometries.csv, .geojson - 78 rings),
│   │                         # catchment_overlap.csv (325 store pairs),
│   │                         # shared_visitor_analysis.csv (325 store pairs),
│   │                         # cannibalization_risk_scores.csv (325 store pairs),
│   │                         # store_cannibalization_summary.csv (26 stores),
│   │                         # marts/ (mart_store_footfall.csv, mart_hourly_footfall.csv, mart_daily_footfall.csv,
│   │                         #        mart_zone_footfall.csv, mart_store_performance.csv)
│   ├── rejected/             # rejected_gps_records.csv (2,161 rows), rejected_store_records.csv (0 rows)
│   └── quality/              # data_quality_report.json
├── data_engineering/
│   ├── generation/           # gps_generator.py, store_generator.py
│   ├── cleaning/             # gps_cleaner.py, store_cleaner.py
│   ├── spatial/              # haversine.py, nearest_store.py, visit_detection.py, sedona_processor.py
│   └── validation/           # data_quality.py
├── analytics/
│   ├── commercial_zoning/    # zone_generator.py, zone_validator.py, store_zone_mapping.py,
│   │                         # visit_zone_mapping.py, zone_summary.py
│   ├── catchment_analysis/   # distance_catchment.py, visitor_origin_analysis.py, catchment_summary.py,
│   │                         # catchment_geometry.py, catchment_overlap.py, __init__.py
│   └── cannibalization/      # store_pair_generation.py, shared_visitor_analysis.py, risk_scoring.py,
│                             # store_risk_summary.py, business_insights.py, __init__.py
├── dbt_geopulse/
│   ├── dbt_project.yml       # dbt project configuration
│   ├── profiles.yml.example  # connection profile template
│   ├── local_runner.py       # local SQL execution & test verification runner
│   ├── models/               # staging (5), intermediate (4), marts (5)
│   └── tests/                # 4 custom dbt SQL tests
├── snowflake/                # connection.py, load_data.py, schemas.sql
├── tests/                    # 11 test modules (37 tests, 100% passing)
│                             # test_cleaning.py, test_generation.py, test_haversine.py, test_nearest_store.py,
│                             # test_visit_detection.py, test_sedona.py, test_project_scaffold.py,
│                             # test_commercial_zoning.py, test_dbt_analytics.py,
│                             # test_catchment.py, test_catchment_geometry.py, test_overlap.py,
│                             # test_shared_visitors.py, test_cannibalization.py
├── documentation/            # Full documentation suite (18 architectural and analytical documents)
├── config/                   # settings.py, __init__.py
├── README.md                 # Developer & user documentation
└── AI_README.md              # AI Project Memory
```

---

## 5. Phase 2 & 3 Completion Audit Results
- **Phase 2 Audit:** Certified in `documentation/phase2_audit.md`. 22,991 cleaned pings, 3,487 visits, Sedona joins verified. Status: **100% COMPLETE**.
- **Phase 3 Audit:** Certified in `documentation/phase3_audit.md`. 6 commercial zones, 14 dbt models certified locally, 5 data marts generated. Status: **100% COMPLETE**.

---

## 6. Phase 4 Development Checklist & Progress

- [x] Phase 3 completion audit (`documentation/phase3_audit.md`) (Nov 27, 2026)
- [x] User origin anchor estimation & travel distance engine (`distance_catchment.py`) (Nov 27, 2026)
- [x] Visitor origin spatial attribution (`visitor_origin_analysis.py`) (Nov 27, 2026)
- [x] Store-level catchment summary scorecard (`catchment_summary.py`) (Nov 27, 2026)
- [x] Geodesic polygon buffer generator (1km, 3km, 5km) (`catchment_geometry.py`) (Nov 27, 2026)
- [x] Analytical circular lens intersection area & IoU calculator (`catchment_overlap.py`) (Nov 27, 2026)
- [x] Deduplicated store pair generation ($N(N-1)/2$) (`store_pair_generation.py`) (Nov 27, 2026)
- [x] Shared visitor co-visitation matrix & Jaccard index (`shared_visitor_analysis.py`) (Nov 27, 2026)
- [x] Multi-indicator cannibalization risk scoring engine (`risk_scoring.py`) (Nov 27, 2026)
- [x] Store-level vulnerability summarization (`store_risk_summary.py`) (Nov 27, 2026)
- [x] Automated business intelligence synthesis (`business_insights.py`) (Nov 27, 2026)
- [x] Phase 4 automated test suite (14 new tests, 37 total tests passing) (Nov 27, 2026)
- [x] Phase 4 documentation (`phase4_methodology.md`, `catchment_analysis.md`, `cannibalization_analysis.md`, `phase4_business_insights.md`, `phase4_report.md`) (Nov 27, 2026)
- [x] Phase 4 Status Confirmation: **100% COMPLETED** (Nov 27, 2026)

---

## 7. Dataset Information (Phase 4 Production Run)

| Dataset | Record Count | File Path | Grain / Entity | Processing Status |
|---|---|---|---|---|
| **Distance-Based Catchment** | 87 | `data/processed/distance_based_catchment.csv` | Store $\times$ Distance Band | Complete (Primary, Secondary, Tertiary, Extended) |
| **Visitor Origin Catchment** | 143 | `data/processed/visitor_origin_catchment.csv` | Store $\times$ Origin Zone | Complete (Dominant origin zone identified) |
| **Store Catchment Summary** | 26 | `data/processed/store_catchment_summary.csv` | Store (`store_id`) | Complete (Walkable, District, Destination profiles) |
| **Catchment Geometries (CSV)** | 78 | `data/processed/store_catchment_geometries/store_catchment_geometries.csv` | Store $\times$ Radius Tier | Complete (Geodesic WKT polygons, geodesic areas) |
| **Catchment Geometries (GeoJSON)** | 78 | `data/processed/store_catchment_geometries/store_catchment_geometries.geojson` | GeoJSON FeatureCollection | Complete (Valid for Kepler.gl) |
| **Catchment Overlap** | 325 | `data/processed/catchment_overlap.csv` | Store Pair ($A < B$) | Complete (Intersection area, asymmetric %, IoU) |
| **Shared Visitor Analysis** | 325 | `data/processed/shared_visitor_analysis.csv` | Store Pair ($A < B$) | Complete (Shared patrons, overlap rates, Jaccard) |
| **Cannibalization Risk Scores** | 325 | `data/processed/cannibalization_risk_scores.csv` | Store Pair ($A < B$) | Complete (Multi-factor score, category multiplier, tiers) |
| **Store Cannibalization Summary** | 26 | `data/processed/store_cannibalization_summary.csv` | Store (`store_id`) | Complete (Peer risk distribution, vulnerability tier) |

---

## 8. Quantitative Analytics Summary (Phase 4 Results)

### 8.1 Catchment Profiles
- **Hyper-Local (Walkable):** 11 stores (42.3%) — Convenience, Pharmacy, Neighborhood Cafes.
- **District-Level:** 12 stores (46.2%) — Grocery, Electronics, Local Apparel.
- **Regional Destination:** 3 stores (11.5%) — Destination Department Stores & Flagship Fashion.

### 8.2 Cannibalization Risk Distribution (325 Store Pairs)
- **High Risk ($\ge 60.0$):** 3 pairs (0.9%)
  1. `STR_021` (*Roast & Bean Midtown*) vs `STR_028` (*Roast & Bean Midtown*): Score **71.02** (Internal Brand Cannibalization, 287m apart, 93.9% overlap).
  2. `STR_017` (*Barneys Corner UES*) vs `STR_025` (*Barneys Corner UES*): Score **61.63** (Internal Brand Cannibalization, 286m apart, 93.9% overlap).
  3. `STR_003` (*7-Express Union Square*) vs `STR_013` (*QuickStop Union Square*): Score **61.02** (Direct Category Competition, 181m apart, 96.2% overlap).
- **Medium Risk (30.0–59.9):** 17 pairs (5.2%) — Co-located category competitors (e.g. *Macy Plaza* vs *Hudson Emporium* Department Stores: Score 58.13).
- **Low Risk ($< 30.0$):** 305 pairs (93.8%) — Cross-category footfall synergy or non-overlapping spheres.

### 8.3 Store Vulnerability Distribution (26 Stores)
- **High Vulnerability:** 6 stores (23.1%)
- **Moderate Vulnerability:** 16 stores (61.5%)
- **Low Vulnerability:** 4 stores (15.4%)

---

## 9. Testing History

```text
Ran 37 tests in 0.352s
OK (100% Pass Rate across all 11 test modules)

Phase 2 Core Tests (13 tests):
- test_gps_cleaner_filters_invalid_records: PASSED
- test_store_cleaner_validates_categories_and_pks: PASSED
- test_gps_generation_and_anomalies: PASSED
- test_store_generation_schema_and_bounds: PASSED
- test_haversine_vectorized_broadcasting: PASSED
- test_known_distance_empire_to_times_square: PASSED
- test_known_distance_london_to_paris: PASSED
- test_nan_handling: PASSED
- test_zero_distance_same_point: PASSED
- test_nearest_store_selection: PASSED
- test_expected_project_directories_exist: PASSED
- test_spatial_proximity_join: PASSED
- test_visit_detection_within_radius_and_dwell: PASSED

Phase 3 Commercial Zoning & dbt Tests (10 tests):
- test_geodesic_polygon_area_calculation: PASSED
- test_point_in_polygon_containment: PASSED
- test_store_zone_mapping_preserves_unmatched: PASSED
- test_visit_zone_mapping_strict_grain: PASSED
- test_zone_generator_and_validator: PASSED
- test_all_models_execute_successfully: PASSED
- test_dbt_custom_assertions_pass: PASSED
- test_mart_store_footfall_grain_and_metrics: PASSED
- test_mart_store_performance_rankings: PASSED
- test_mart_zone_footfall_conservation: PASSED

Phase 4 Catchment & Cannibalization Tests (14 tests):
- test_assign_distance_band: PASSED
- test_distance_catchment_output_structure: PASSED
- test_store_catchment_summary_card: PASSED
- test_visitor_origin_structure: PASSED
- test_generate_geodesic_circle_properties: PASSED
- test_geometry_csv_and_geojson_files: PASSED
- test_circular_intersection_identical_centers: PASSED
- test_circular_intersection_no_overlap: PASSED
- test_circular_intersection_partial_overlap: PASSED
- test_catchment_overlap_csv: PASSED
- test_shared_visitor_dataset: PASSED
- test_store_pair_generation_completeness: PASSED
- test_risk_scores_dataset: PASSED
- test_store_cannibalization_summary: PASSED
```

---

## 10. Current Status & Next Steps
- **Current Status:** Phases 1, 2, 3, and 4 are **100% COMPLETE**.
- **Next Phase:** Phase 5 — Site Selection & Expansion Recommender, Kepler.gl Geospatial Map Integration, Plotly Performance Dashboards, and Apache Airflow DAG Orchestration.
- **Git Branch:** Clean working tree on `Kamal-Geopulse` (all work maintained locally, STRICTLY NO GIT PUSH).
