# GeoPulse – Phase 5 Completion Report
## Kepler.gl Interactive Geospatial Dashboard

**Project Name:** GeoPulse – Hyper-Local Retail Mobility Analytics  
**Phase:** Phase 5  
**Scheduled Duration:** December 2–5, 2026  
**Completion Date:** December 4, 2026 (Ahead of Schedule)  
**Status:** **COMPLETED (Local Repository — Not Pushed to GitHub)**

---

## 1. Phase 4 Audit Summary
Before starting Phase 5 development, all Phase 4 modules, outputs, and test suites were audited (`documentation/phase4_audit.md`):
- All 11 Python modules in `analytics/catchment_analysis/` and `analytics/cannibalization/` were verified operational.
- All 8 Phase 4 tabular/spatial datasets (`distance_based_catchment.csv`, `visitor_origin_catchment.csv`, `store_catchment_summary.csv`, `store_catchment_geometries.csv/.geojson`, `catchment_overlap.csv`, `shared_visitor_analysis.csv`, `cannibalization_risk_scores.csv`, `store_cannibalization_summary.csv`) passed schema, coordinate, non-duplication, and value-bounds validation.
- **Audit Correction Applied:** Fixed a count discrepancy in `AI_README.md` Section 8.1 (`Hyper-Local: 14, District-Level: 4, Regional Destination: 8` instead of `11 / 12 / 3`).
- **Audit Finding Addressed in Phase 5 Design:** `mart_daily_footfall.csv` and `mart_hourly_footfall.csv` had `visit_date` coerced to integer `2026` during Phase 3's SQLite `local_runner.py` run. To support genuine `2026-11-01` – `2026-11-07` date filtering and daily/weekday-weekend analytics without altering Phase 3 artifacts, the dashboard sources temporal visit breakdowns directly from `visit_zone_mapping.csv` (3,487 verified visits) while preserving exact parity with `mart_store_footfall.csv` and `mart_zone_footfall.csv`.

---

## 2. Phase 4 Completion Status
**Phase 4 Status:** **100% COMPLETED AND CERTIFIED READY FOR PHASE 5.** All 37 Phase 2–4 automated unit/integration tests pass.

---

## 3. Dashboard Architecture
The Phase 5 dashboard uses a modular **Streamlit + Kepler.gl + Plotly** architecture inside `dashboard/`:
- **Data Layer (`dashboard/data/`):** Validated loading (`data_loader.py`), schema/WGS84/WKT validation (`data_validator.py`), and 300s TTL caching (`data_cache.py`).
- **Component Layer (`dashboard/components/`):** Global filtering (`filters.py`), non-hardcoded KPI computation (`kpi_cards.py`), 11 Plotly analytical charts (`charts.py`), 7 Kepler.gl geospatial DataFrame builders (`map_layers.py`), and header/sidebar controls (`navigation.py`).
- **Mapping Engine (`dashboard/maps/`):** Layer visual encoding & tooltips (`layer_config.py`), Manhattan-centered dark/MapLibre config (`kepler_config.py`), and HTML renderer/exporter (`map_generator.py`).
- **Pages (`dashboard/pages/`):** Five dedicated analytical views (`overview.py`, `footfall.py`, `geographic_analysis.py`, `catchment_analysis.py`, `cannibalization.py`).
- **Application Entry (`dashboard/app.py`):** Main Streamlit controller with custom styling (`assets/styles.css`).

---

## 4. Technology Integration
- **Streamlit (`1.68.0`):** Multi-section interactive web framework, sidebar filter state, KPI metrics, and `st.iframe` rendering.
- **Kepler.gl (`0.4.0`):** Primary WebGL geospatial map engine via `keplergl._html_export.export_map_html`, using free MapLibre `dark-matter` basemap when `MAPBOX_API_KEY` is unset (and Mapbox `dark` when configured).
- **Plotly (`7.2.0`):** Interactive dark-themed charts for diurnal footfall, daily trends, distance bands, risk factor decomposition, and overlap scatter plots.
- **Shapely (`2.2.0`) & GeoPandas (`1.2.1`):** Exact geometric polygon intersections for 3 km catchment overlap lenses.
- **Pandas (`3.1.2`) & NumPy (`2.5.5`):** Fast vectorized filtering and dynamic KPI aggregation.

---

## 5. Dashboard Sections
1. **Executive Overview:** 6 portfolio KPI cards, Top Stores & Top Zones charts, embedded interactive Kepler.gl overview map, and top-10 store/zone ranking tables.
2. **Footfall Analytics:** Hourly diurnal curve with peak-hour callout, daily trend (`2026-11-01` to `2026-11-07`), store-wise comparison, normalized Weekday vs. Weekend comparison, and store peak-hour/dwell table.
3. **Geographic Analysis:** Full interactive Kepler.gl map with checkboxes for all 7 layers, adjustable **Hexagon Radius (km)** slider (`0.10–1.00 km`), layer feature counters, clear Mobility vs. Confirmed Visits disclaimer, and `.html` map download button.
4. **Catchment Analysis:** Profile counts, distance-band visit bar chart, visitor-origin zone distribution, stacked store catchment profile comparison, Kepler.gl catchment & overlap lens map, and overlap scorecards.
5. **Cannibalization Analysis:** Mobility-based risk tier summary, weighted factor explanation, risk tier donut chart, overlap vs. shared visitors scatter plot, stacked factor contribution chart, interactive Kepler.gl risk arc map, and store vulnerability scorecard.

---

## 6. KPI Definitions (Live Dataset Calculations)
All 6 KPI cards compute directly from active filtered DataFrames (unfiltered portfolio baseline verified against dbt & Phase 4):
1. **Active Stores (`26`):** Distinct active `store_id` values in filtered `stores`.
2. **Total Visits (`3,487`):** Row count of filtered confirmed dwell visits (`dwell_time_minutes >= 5.0`, radius $\le 50\text{m}$).
3. **Unique Visitors (`500`):** Distinct `user_id` count across filtered confirmed visits.
4. **Commercial Zones (`6`):** Distinct `zone_id` polygons matching filtered regions/zones.
5. **Avg Dwell Time (`22.83 min`):** Arithmetic mean of `dwell_time_minutes` across filtered visits.
6. **High-Risk Store Pairs (`3`):** Count of evaluated store pairs with `risk_tier == "High Risk"` (Risk Score $\ge 60.0$).

---

## 7. Map Layer Descriptions (Kepler.gl)
1. **`retail_stores` (Point):** Active stores colored by `store_category`, sized by `total_visits`, with `store_id` labels and tooltips (`store_name`, `store_id`, `store_category`, `zone_name`, `total_visits`, `unique_visitors`).
2. **`gps_mobility_heatmap` (Heatmap):** Privacy-safe spatial grid density (`round(lat, 4), round(lon, 4)`) weighted by `observation_count`, explicitly labeled *"Aggregated Mobility Observations (Not Confirmed Visits)"* with zero `user_id` exposure.
3. **`footfall_hexagons` (3D Hexagon):** Confirmed visit intensity aggregated with user-adjustable `worldUnitSize` (`0.10–1.00 km`), displaying `visit_count` and `unique_visitors`.
4. **`commercial_zones` (WKT Polygon):** Six Manhattan commercial zone boundaries colored by `total_visits`, tooltips showing `zone_name`, `zone_id`, `zone_type`, `store_count`, `total_visits`, `unique_visitors`.
5. **`store_catchments` (WKT Polygon):** Geodesic 1 km (primary), 3 km (secondary), and 5 km (tertiary) catchment rings colored by `catchment_tier`, tooltips showing `store_id`, `store_name`, `catchment_category`, `area_sq_km`, `unique_visitors`, `total_visits`.
6. **`catchment_overlap` (WKT Intersection Polygon):** Exact Shapely geometric intersection lens polygons for overlapping 3 km trade areas colored by `intersection_over_union`, tooltips showing `store_a_name`, `store_b_name`, `intersection_area_sq_km`, `store_a_overlap_percentage`, `store_b_overlap_percentage`, `intersection_over_union`.
7. **`cannibalization_risk` (Arc):** Store-pair arcs colored and weighted by `cannibalization_risk_score`, tooltips showing `store_a_name`, `store_b_name`, `distance_km`, `catchment_overlap_pct`, `shared_visitors`, `jaccard_similarity`, `cannibalization_risk_score`, `risk_tier`, clearly labeled as mobility-based potential risk (not proven sales loss).

---

## 8. Data Sources
Consumes 15 CSVs + 2 GeoJSON assets from `data/processed/`, `data/reference/`, and `data/processed/marts/` (`store_zone_mapping.csv`, `visit_zone_mapping.csv`, `cleaned_gps_mobility.csv` [aggregated without `user_id`], `commercial_zones.csv/.geojson`, `mart_store_footfall.csv`, `mart_zone_footfall.csv`, `mart_store_performance.csv`, `distance_based_catchment.csv`, `visitor_origin_catchment.csv`, `store_catchment_summary.csv`, `store_catchment_geometries.csv/.geojson`, `catchment_overlap.csv`, `shared_visitor_analysis.csv`, `cannibalization_risk_scores.csv`, `store_cannibalization_summary.csv`).

---

## 9. Interactive Filter Implementation
Implemented 7 global filters in `dashboard/components/filters.py` (`FilterState` + `apply_filters`):
1. **Date Range** (`2026-11-01` to `2026-11-07`)
2. **Geographic Region** (`Midtown`, `Union Square / Flatiron`, `Upper East Side`, `SoHo`, `Financial District`)
3. **Commercial Zone** (`ZN_001`–`ZN_006`, `UNZONED`)
4. **Store Category** (7 retail categories)
5. **Store** (26 active stores; single-store selection preserves all 25 peer comparisons)
6. **Catchment Category & Buffer Rings** (`Hyper-Local`, `District-Level`, `Regional Destination`; `1/3/5 km`)
7. **Cannibalization Risk Tier** (`High Risk`, `Medium Risk`, `Low Risk`)

---

## 10. Testing Results
Executed full test suite (`& 'c:\Users\yash\geoplus\.venv\Scripts\python.exe' -m unittest discover -s tests -v`):
- **Total Tests:** **53 / 53 PASSED in 3.069s** (0 failures, 0 errors, 0 skipped).
- **Phase 5 Tests Added (16 tests across 4 files):**
  - `tests/test_dashboard_data.py` (4 tests): Dataset loading/validation, privacy exclusion of `user_id`, exact KPI parity with dbt/Phase 4, invalid/missing dataset handling.
  - `tests/test_dashboard_filters.py` (7 tests): Verified each of the 7 global filters mutates KPIs, visits, GPS bins, zones, catchments, and pairs accurately.
  - `tests/test_dashboard_maps.py` (3 tests): Verified all 7 map layers, Kepler.gl config/tooltips, and standalone Kepler.gl HTML rendering.
  - `tests/test_dashboard_app.py` (2 tests): Verified all 11 Plotly figures and Streamlit `AppTest` execution across all 5 dashboard sections with zero exceptions.
- **Live HTTP Verification:** Started `streamlit run dashboard/app.py --server.headless true --server.port 8501` and confirmed HTTP `200` response.

---

## 11. Performance Improvements
- Raw GPS mobility (`22,991` rows) is loaded with `usecols=["timestamp", "latitude", "longitude"]` and pre-aggregated into ~11m spatial grid bins, preventing browser WebGL slowdown and ensuring individual trajectories (`user_id`) never leave the backend.
- All loaded datasets are cached in memory via a 300s TTL cache (`data_cache.py`).
- Overlap intersection polygon generation focuses on overlapping pairs sorted by IoU (capped at top 80 pairs for responsive polygon rendering).

---

## 12. Visual Verification & Screenshots Status
- Headless Streamlit `AppTest` verified rendering across all 5 sections (`Executive Overview`, `Footfall Analytics`, `Geographic Analysis`, `Catchment Analysis`, `Cannibalization Analysis`) with zero runtime exceptions, and live server probing returned HTTP `200` on `http://localhost:8501`.
- Live Chrome screenshot capture via `chrome_devtools` could not connect because Chrome remote debugging (`DevToolsActivePort`) was not enabled in the local browser session; therefore, no fabricated screenshot files are included.

---

## 13. Files Created and Modified

**Created:**
- `dashboard/__init__.py`, `dashboard/app.py`, `dashboard/README.md`
- `dashboard/assets/styles.css`
- `dashboard/data/__init__.py`, `data_cache.py`, `data_validator.py`, `data_loader.py`
- `dashboard/components/__init__.py`, `filters.py`, `kpi_cards.py`, `charts.py`, `map_layers.py`, `navigation.py`
- `dashboard/maps/__init__.py`, `layer_config.py`, `kepler_config.py`, `map_generator.py`
- `dashboard/pages/__init__.py`, `overview.py`, `footfall.py`, `geographic_analysis.py`, `catchment_analysis.py`, `cannibalization.py`
- `tests/test_dashboard_data.py`, `tests/test_dashboard_filters.py`, `tests/test_dashboard_maps.py`, `tests/test_dashboard_app.py`
- `documentation/phase4_audit.md`, `documentation/dashboard_architecture.md`, `documentation/dashboard_user_guide.md`, `documentation/phase5_report.md`

**Modified:**
- `requirements.txt` (added `streamlit>=1.32.0`)
- `AI_README.md` (fixed Phase 4 profile counts and documented complete Phase 5 architecture, layers, tests, and status)

---

## 14. Known Issues
- **Windows Sandbox `AppTest` Hang:** Running `streamlit.testing.v1.AppTest` inside restricted Windows sandbox mode hangs due to Streamlit runtime thread/IPC restrictions; running tests outside the sandbox (`BypassSandbox: true` / normal local shell) executes all 53 tests cleanly in 3.07s.
- **Mapbox Basemap Token:** Default `MAPBOX_API_KEY` is unset in `.env`, so `kepler_config.py` defaults to free MapLibre `dark-matter` basemap styling; Kepler.gl CDN assets require internet access when viewed in a browser.

---

## 15. Pending Work
- Phase 6: Apache Airflow DAG orchestration (`airflow/dags/`), automated pipeline scheduling, end-to-end automated data refresh, and Snowflake live warehouse sync once credentials are configured.

---

## 16. Git Status
All changes reside cleanly on local branch `Kamal-Geopulse` as uncommitted local modifications/new files (no automated commits or pushes executed).

---

## 17. GitHub Publishing Confirmation
**STRICTLY ZERO CODE PUSHED TO GITHUB.** No `git push`, PR creation, or remote branch modification was performed.

---

## 18. Phase 6 Recommendations
1. Build Apache Airflow DAGs in `airflow/dags/` orchestrating: Data Generation/Cleaning $\rightarrow$ Spatial Processing $\rightarrow$ Commercial Zoning $\rightarrow$ dbt Transformations $\rightarrow$ Catchment & Cannibalization $\rightarrow$ Dashboard Cache Refresh.
2. Fix Phase 3's `dbt_geopulse/local_runner.py` date expression handling so `mart_daily_footfall` and `mart_hourly_footfall` preserve `YYYY-MM-DD` strings natively in SQLite fallback mode.
3. Add a store whitespace/site-selection suitability scoring layer for Phase 6 expansion recommendations (e.g., evaluating `ZN_006` Chelsea / Meatpacking which currently has 0 stores).
