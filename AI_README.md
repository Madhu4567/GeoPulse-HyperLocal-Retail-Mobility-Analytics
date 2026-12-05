# GeoPulse AI Project Memory

> **Notice:** This file serves as the permanent external memory, development context, and state tracker for AI agents collaborating on the **GeoPulse – Hyper-Local Retail Mobility Analytics** platform. Every AI session MUST read this file before beginning work and update it before completing a session.

---

## 1. Project Overview
- **Project Name:** GeoPulse – Hyper-Local Retail Mobility Analytics
- **Project Objective:** Convert anonymized synthetic GPS mobility streams, retail store locations, and commercial zoning geometries into actionable business insights regarding footfall, catchment basins, territory overlap, cannibalization, and interactive geospatial intelligence.
- **Business Problem:** Retailers lack transparent, hyper-local intelligence to measure true store catchment boundaries, understand visitor dwell behavior, prevent self-cannibalization between nearby franchise stores, and identify high-potential expansion zones.
- **Target Users:** Retail portfolio strategists, franchise planners, commercial real estate developers, and marketing analysts.
- **Expected Outcomes:** Cleaned mobility datasets, Haversine nearest-store proximity mapping, visit candidate dwell detection, commercial zoning point-in-polygon containment, dbt analytical marts, catchment buffers, cannibalization risk scorecards, and an interactive Kepler.gl + Plotly geospatial dashboard.

---

## 2. Technology Stack

| Technology | Purpose | Module | Version / Target |
|---|---|---|---|
| **Python** | Primary development language & pipeline logic | Cross-Module | 3.12 (`.venv`) |
| **Pandas** | Tabular cleaning, manipulation, and transformations | Module 1–5 | 3.1.2 |
| **NumPy** | Vectorized mathematical operations & Haversine | Module 1–5 | 2.5.5 |
| **Shapely / GeoPandas** | Geometry handling, catchment overlap intersections | Module 4 & 5 | Shapely 2.2.0 / GeoPandas 1.2.1 |
| **Haversine** | Great-circle geographic distance calculations | Module 1–4 | Custom vectorized engine |
| **Spatial / Geodesic Engine** | Geodesic polygon area ($km^2$), circular lens intersection, ray-casting point-in-polygon | Module 2 & 4 | Custom spherical excess engine |
| **Apache Sedona / Spatial Engine** | Spatial joins, point geometry & radius joins | Module 1 | Dual-mode: Sedona ready + Local Fallback |
| **Snowflake** | Cloud Data Warehouse (RAW, STAGING, PROCESSED, ANALYTICS) | Module 1 & 2 | DDL schemas & loaders ready (upload blocked on credentials) |
| **dbt (dbt-snowflake)** | In-warehouse SQL transformations (Staging, Int, Marts) | Module 2 | 14 ANSI models + local execution runner |
| **Catchment Engine** | Distance bands, origin attribution, geodesic buffers, lens overlap | Module 4 | Custom analytical engine |
| **Cannibalization Engine** | Shared visitors, Jaccard similarity, multi-factor risk scoring | Module 4 | Custom multi-indicator engine |
| **Kepler.gl** | Interactive 7-layer WebGL geospatial map rendering | Module 5 | `keplergl==0.4.0` (`export_map_html`) |
| **Plotly** | 11 dark-themed interactive analytical charts | Module 5 | `plotly==7.2.0` |
| **Streamlit** | Dashboard web application & interactive filtering UI | Module 5 | `streamlit==1.68.0` |
| **unittest / pytest** | Automated test suite | Cross-Module | 53/53 passing tests (100% pass rate in 3.07s) |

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
8. **Dashboard & Orchestration Layer:** Streamlit + Kepler.gl 7-layer geospatial dashboard + Plotly charts (`dashboard/`, Phase 5 complete); Apache Airflow DAGs planned for Phase 6.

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
│   │                         # distance_based_catchment.csv (87 rows), visitor_origin_catchment.csv (143 rows),
│   │                         # store_catchment_summary.csv (26 stores),
│   │                         # store_catchment_geometries/ (csv & geojson - 78 rings),
│   │                         # catchment_overlap.csv (325 pairs), shared_visitor_analysis.csv (325 pairs),
│   │                         # cannibalization_risk_scores.csv (325 pairs), store_cannibalization_summary.csv (26 stores),
│   │                         # marts/ (5 dbt mart CSVs)
│   ├── rejected/             # rejected_gps_records.csv (2,161 rows), rejected_store_records.csv (0 rows)
│   └── quality/              # data_quality_report.json
├── data_engineering/
│   ├── generation/           # gps_generator.py, store_generator.py
│   ├── cleaning/             # gps_cleaner.py, store_cleaner.py
│   ├── spatial/              # haversine.py, nearest_store.py, visit_detection.py, sedona_processor.py
│   └── validation/           # data_quality.py
├── analytics/
│   ├── commercial_zoning/    # zone_generator.py, zone_validator.py, store_zone_mapping.py, visit_zone_mapping.py, zone_summary.py
│   ├── catchment_analysis/   # distance_catchment.py, visitor_origin_analysis.py, catchment_summary.py,
│   │                         # catchment_geometry.py, catchment_overlap.py, __init__.py
│   └── cannibalization/      # store_pair_generation.py, shared_visitor_analysis.py, risk_scoring.py,
│                             # store_risk_summary.py, business_insights.py, __init__.py
├── dashboard/
│   ├── app.py                # Main Streamlit dashboard entry point
│   ├── README.md             # Dashboard usage documentation
│   ├── assets/styles.css     # Dark geospatial UI theme CSS
│   ├── data/                 # data_loader.py, data_validator.py, data_cache.py
│   ├── components/           # filters.py, kpi_cards.py, charts.py, map_layers.py, navigation.py
│   ├── maps/                 # layer_config.py, kepler_config.py, map_generator.py
│   └── pages/                # overview.py, footfall.py, geographic_analysis.py, catchment_analysis.py, cannibalization.py
├── dbt_geopulse/             # dbt project, 14 models, 4 custom tests, local_runner.py
├── snowflake/                # connection.py, load_data.py, schemas.sql
├── tests/                    # 15 test modules (53 tests, 100% passing)
├── documentation/            # Full architecture, audit, methodology, dashboard guide & phase reports (22 docs)
├── config/                   # settings.py, __init__.py
├── requirements.txt          # Python dependencies (updated with streamlit>=1.32.0)
├── README.md                 # Developer & user documentation
└── AI_README.md              # AI Project Memory
```

---

## 5. Phase 2, 3 & 4 Audit Results
- **Phase 2 Audit:** Certified in `documentation/phase2_audit.md`. 22,991 cleaned pings, 3,487 visits, Sedona joins verified. Status: **100% COMPLETE**.
- **Phase 3 Audit:** Certified in `documentation/phase3_audit.md`. 6 commercial zones, 14 dbt models certified locally, 5 data marts generated. Status: **100% COMPLETE**.
- **Phase 4 Audit (`documentation/phase4_audit.md`, Dec 4, 2026):**
  - Verified all 11 Phase 4 Python modules, all 8 output datasets (0 unexpected nulls, 0 duplicates, 0 self-pairs, exact bounds), and 14/14 Phase 4 unit tests.
  - **Correction Made:** Fixed `AI_README.md` Section 8.1 catchment profile counts from `11/12/3` to verified `14 Hyper-Local (53.8%), 4 District-Level (15.4%), 8 Regional Destination (30.8%)`.
  - **Design Note:** Detected that `mart_daily_footfall.csv` and `mart_hourly_footfall.csv` collapsed `visit_date` to integer `2026` in Phase 3 SQLite `local_runner.py`; resolved in Phase 5 by sourcing real `2026-11-01` – `2026-11-07` timestamps from `visit_zone_mapping.csv` while keeping exact KPI parity (`3,487` visits, `500` unique visitors, `22.83 min` avg dwell).
  - **Final Phase 4 Status:** **100% COMPLETE**.

---

## 6. Phase 5 Development Checklist & Progress

- [x] Phase 4 audit (`documentation/phase4_audit.md`) (Dec 4, 2026)
- [x] Pending Phase 4 count correction & dependency installation completed (Dec 4, 2026)
- [x] Dashboard architecture (`dashboard/` + `documentation/dashboard_architecture.md`) (Dec 4, 2026)
- [x] Data integration (`data_loader.py`, `data_validator.py`, `data_cache.py`) (Dec 4, 2026)
- [x] Executive overview (`dashboard/pages/overview.py`) (Dec 4, 2026)
- [x] KPI cards (`dashboard/components/kpi_cards.py`) (Dec 4, 2026)
- [x] Store location layer (`retail_stores`) (Dec 4, 2026)
- [x] GPS heatmap (`gps_mobility_heatmap` — privacy-safe spatial grid) (Dec 4, 2026)
- [x] Hexagon aggregation (`footfall_hexagons` — adjustable radius) (Dec 4, 2026)
- [x] Commercial zone layer (`commercial_zones`) (Dec 4, 2026)
- [x] Catchment layer (`store_catchments` — 1km, 3km, 5km rings) (Dec 4, 2026)
- [x] Catchment overlap layer (`catchment_overlap` — Shapely lens polygons) (Dec 4, 2026)
- [x] Cannibalization risk layer (`cannibalization_risk` — store-pair arcs) (Dec 4, 2026)
- [x] Footfall analytics (`dashboard/pages/footfall.py`) (Dec 4, 2026)
- [x] Catchment analytics (`dashboard/pages/catchment_analysis.py`) (Dec 4, 2026)
- [x] Cannibalization analytics (`dashboard/pages/cannibalization.py`) (Dec 4, 2026)
- [x] Interactive filters (`dashboard/components/filters.py` — 7 global filters) (Dec 4, 2026)
- [x] Dashboard testing (16 new tests; 53/53 total passing + HTTP 200 live server) (Dec 4, 2026)
- [x] Performance optimization (usecols, spatial grid aggregation, 300s TTL cache) (Dec 4, 2026)
- [x] Documentation (`dashboard_architecture.md`, `dashboard_user_guide.md`, `dashboard/README.md`) (Dec 4, 2026)
- [x] Phase 5 completion report (`documentation/phase5_report.md`) (Dec 4, 2026)

---

## 7. Dashboard Architecture & Data Sources

- **Application Framework:** Streamlit `1.68.0` (`dashboard/app.py`) with 5 modular views (`overview`, `footfall`, `geographic_analysis`, `catchment_analysis`, `cannibalization`).
- **Kepler.gl Integration:** `keplergl==0.4.0` HTML export (`export_map_html`) rendered via `st.iframe` (with `components.html` fallback), dark UI theme, `dark-matter` free MapLibre basemap default (`dark` when `MAPBOX_API_KEY` set).
- **Filter Architecture:** Pure `FilterState` + `apply_filters()` mutates stores, visits, GPS density bins, zones, catchments, overlap lenses, and cannibalization pairs consistently across KPIs, Plotly charts, tables, and Kepler.gl layers.
- **Dashboard Data Sources (All Validated, 0 Missing):**
  - `store_zone_mapping.csv` (26 active stores filtered from 30), `visit_zone_mapping.csv` (3,487 visits), `cleaned_gps_mobility.csv` (22,991 pings aggregated without `user_id`), `commercial_zones.csv` & `.geojson` (6 zones), 5 dbt mart CSVs (`mart_store_footfall`, `mart_zone_footfall`, `mart_store_performance`), 6 Phase 4 catchment outputs, and 3 Phase 4 cannibalization outputs.

---

## 8. Map Layer Documentation (Kepler.gl)

| Layer Name | Source Dataset | Geometry Type | Viz Type | Key Tooltip Fields | Filter Behavior | Status |
|---|---|---|---|---|---|---|
| `retail_stores` | `store_zone_mapping` + `mart_store_footfall` | Point (`lat`, `lon`) | Point | Store Name, ID, Category, Zone, Total Visits, Unique Visitors | Store, Category, Zone, Catchment Profile, Region, Date Range | Tested & Validated |
| `gps_mobility_heatmap` | `cleaned_gps_mobility` (aggregated grid) | Point (`lat_bin`, `lon_bin`) | Heatmap | Observation Count, Data Source Label | Date Range, Region bbox | Tested & Validated (No `user_id`) |
| `footfall_hexagons` | `visit_zone_mapping` (confirmed visits) | Point (`lat`, `lon`) | 3D Hexagon | Visit Count, Unique Visitors | Date Range, Store, Category, Zone, Region | Tested & Validated |
| `commercial_zones` | `commercial_zones` + `mart_zone_footfall` | WKT Polygon | GeoJSON | Zone Name, ID, Type, Store Count, Visits, Unique Visitors | Commercial Zone, Region, Date Range | Tested & Validated |
| `store_catchments` | `store_catchment_geometries` + `catchment_summary` | WKT Polygon | GeoJSON | Store ID, Name, Catchment Category, Area ($\text{km}^2$), Unique Visitors, Visits | Store, Category, Zone, Catchment Profile & Tiers | Tested & Validated |
| `catchment_overlap` | `catchment_overlap` + Shapely 3km intersection | WKT Polygon | GeoJSON | Store A, Store B, Intersection Area, Overlap % (A & B), IoU | Store, Category, Zone, Risk Tier | Tested & Validated |
| `cannibalization_risk` | `cannibalization_risk_scores` + store coords | Origin-Dest Arc | Arc | Store A, Store B, Distance, Overlap %, Shared Visitors, Jaccard, Score, Risk Tier | Store, Category, Zone, Risk Tier | Tested & Validated |

---

## 9. Quantitative Analytics Summary (Phase 4 & 5 Verified Baseline)
- **Portfolio KPIs (Unfiltered):** `26` Active Stores | `3,487` Confirmed Visits | `500` Unique Visitors | `6` Commercial Zones | `22.83 min` Avg Dwell Time | `3` High-Risk Store Pairs.
- **Catchment Profiles (26 Stores):** `14` Hyper-Local (53.8%) | `4` District-Level (15.4%) | `8` Regional Destination (30.8%).
- **Cannibalization Risk (325 Pairs):** `3` High Risk (0.9%: *Roast & Bean Midtown* `71.02`, *Barneys Corner UES* `61.63`, *7-Express vs QuickStop Union Sq* `61.02`) | `17` Medium Risk (5.2%) | `305` Low Risk (93.8%).
- **Store Vulnerability:** `6` High | `16` Moderate | `4` Low Vulnerability.

---

## 10. Errors and Solutions
- **Kepler.gl 0.4.0 `_repr_html_` Removal:** `KeplerGl` in `keplergl==0.4.0` uses `anywidget` and removed `_repr_html_()`.
  - *Solution:* Used `keplergl._html_export.export_map_html(...)` directly in `dashboard/maps/map_generator.py`, avoiding IPython/anywidget comm overhead and improving Streamlit compatibility.
- **Streamlit 1.68.0 Deprecations:** `use_container_width=True` and `st.components.v1.html` emitted deprecation warnings past 2025/2026 cutoffs.
  - *Solution:* Updated to `width="stretch"` and shared `embed_kepler_html()` using `st.iframe(..., width="stretch")` with backward-compatible fallback.
- **Pandas 3.1.2 `dt.dayofweek` Warning:** Replaced `ts.dt.dayofweek` with `ts.dt.day_of_week` in `dashboard/data/data_loader.py`.
- **Windows Sandbox `AppTest` Hang:** Streamlit `AppTest.from_file()` blocks inside restricted sandbox mode; running outside sandbox (`BypassSandbox: true` / standard local Python) passes all 53 tests in 3.07s.

---

## 11. Technical Decisions
1. **Privacy-Safe GPS Grid Aggregation:** Stripped `user_id` and `location_id` at read time (`usecols=["timestamp", "latitude", "longitude"]`) and binned pings to ~11m (`round(4)`) spatial cells before sending to Kepler.gl.
2. **Shapely Lens Intersections:** Computed exact geometric intersection polygons for overlapping 3 km store buffers (`catchment_overlap` layer) so Kepler.gl highlights true geographic overlap regions rather than only center points.
3. **Free MapLibre Default Basemap:** Selected `dark-matter` when `MAPBOX_API_KEY` is absent so the dashboard works out-of-the-box without paid tokens.
4. **Canonical Visit Temporal Sourcing:** Read exact `2026-11-01` – `2026-11-07` dates from `visit_zone_mapping.csv` to guarantee accurate Date Range filtering and Daily/Weekday trends while matching dbt store/zone totals (`3,487` visits).

---

## 12. Testing History

```text
Ran 53 tests in 3.069s
OK (100% Pass Rate across all 15 test modules)

Phase 2 Core Tests: 13/13 PASSED
Phase 3 Commercial Zoning & dbt Tests: 10/10 PASSED
Phase 4 Catchment & Cannibalization Tests: 14/14 PASSED
Phase 5 Dashboard Tests (16/16 PASSED):
- test_dashboard_data.py (4 tests): PASSED (all datasets valid, privacy preserved, exact KPI parity, invalid/missing checks)
- test_dashboard_filters.py (7 tests): PASSED (Date, Store, Category, Zone, Catchment Profile/Tiers, Risk Tier, Region)
- test_dashboard_maps.py (3 tests): PASSED (7 layers valid, Kepler config/tooltips, Kepler HTML export)
- test_dashboard_app.py (2 tests): PASSED (11 Plotly charts valid, Streamlit AppTest across all 5 sections)
```

---

## 13. Current Status & Phase 6 Preparation
- **Last Completed Task:** Phase 5 Kepler.gl Interactive Geospatial Dashboard (`100% COMPLETE`, verified via 53/53 passing tests and live HTTP 200 check on `http://localhost:8501`).
- **Known Blockers / Notes:** Live Chrome DevTools visual screenshot capture was unavailable because Chrome remote debugging (`DevToolsActivePort`) was not active in the user's Chrome session.
- **Git Branch & Version Control:** All changes remain **uncommitted and local** on `Kamal-Geopulse`. **STRICTLY NO GIT PUSH** executed.
- **Phase 6 Preparation (Apache Airflow Orchestration & Site Selection):**
  - Implement end-to-end Airflow DAGs in `airflow/dags/` for automated pipeline scheduling, validation checks, dbt execution, Phase 4 catchment/cannibalization refresh, and dashboard cache invalidation.
  - Fix SQLite date string coercion in `dbt_geopulse/local_runner.py`.
  - Add whitespace retail expansion scoring (`ZN_006` Chelsea / Meatpacking opportunity).
