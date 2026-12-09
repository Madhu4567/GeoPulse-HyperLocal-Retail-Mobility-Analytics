# GeoPulse – Hyper-Local Retail Mobility Analytics
## Final Technical Project Report

**Project Title:** GeoPulse – Hyper-Local Retail Mobility Analytics  
**Study Area:** Manhattan Core, New York City (`WGS84 / EPSG:4326`)  
**Report Date:** December 9, 2026  

---

## 1. Abstract
GeoPulse is an end-to-end geospatial retail analytics platform designed to convert anonymized synthetic GPS mobility observations, retail store coordinates, and commercial zoning boundaries into actionable retail intelligence. Across a multi-layer pipeline combining Python data engineering, Haversine distance geometry, Apache Sedona/local spatial joins, commercial zoning, dbt SQL transformations, store catchment profiling, circular lens overlap modeling, multi-factor cannibalization risk scoring, Apache Airflow orchestration, and an interactive Kepler.gl + Plotly dashboard, GeoPulse transforms `25,152` raw GPS pings into `3,487` verified store visits, `6` commercial zone scorecards, `78` geodesic catchment rings, and `325` store-pair cannibalization assessments.

---

## 2. Introduction
Modern retail site selection and store portfolio management require understanding customer movement beyond point-of-sale receipts. GeoPulse bridges raw spatiotemporal telemetry and executive spatial intelligence through privacy-safe aggregation and rigorous analytical separation between pedestrian proximity, confirmed dwell visitation, trade area overlap, and competitive cannibalization risk.

---

## 3. Problem Statement
1. **Conflation of Proximity with Visitation:** Counting every GPS ping passing near a storefront distorts footfall.
2. **Lack of Catchment Visibility:** Store operators need quantified distance bands (`0–1 km`, `1–3 km`, `3–5 km`, `>5 km`) and visitor origin zones.
3. **Unmeasured Trade Area Overlap & Cannibalization:** Opening new stores in dense urban corridors can dilute sister stores or intensify direct category competition.
4. **Fragmented Tooling:** Geospatial calculations, SQL warehousing, workflow orchestration, and map visualization must operate as one repeatable pipeline.

---

## 4. Objectives
- Clean and audit anonymized GPS mobility streams while preserving rejected records.
- Detect confirmed store visits using configurable spatial radius ($\le 50\text{m}$) and dwell duration ($5–180\text{ min}$) rules.
- Map stores and visits to non-overlapping Manhattan commercial districts using point-in-polygon logic and geodesic areas.
- Materialize Staging, Intermediate, and Mart analytical tables in dbt.
- Quantify distance-based catchments, circular lens overlaps (IoU), shared patrons (Jaccard), and cannibalization risk scores (`0–100`).
- Orchestrate all 11 workflow stages via Apache Airflow (`geopulse_pipeline`) and visualize insights in Kepler.gl + Plotly.

---

## 5. Scope
- **Included:** Synthetic Manhattan GPS mobility (`Nov 1–7, 2026`, `500` users, `25,152` pings), `30` stores (`26` active, `4` inactive across `7` retail categories), `6` commercial zones, local dbt execution, Snowflake DDL/loaders, 11-task Airflow DAG, interactive Streamlit + Kepler.gl dashboard.
- **Excluded / Future Scope:** Live POS financial revenue data, real-time Kafka streaming, and live Snowflake cloud execution (awaiting external credentials).

---

## 6. Existing Problem and Proposed Solution
Traditional BI tools treat store locations as isolated tabular records without spherical geometry or spatiotemporal dwell clustering. GeoPulse resolves this by pairing vectorized Haversine & spherical-excess geodesic engines with SQL dbt marts, Shapely polygon intersections, and WebGL Kepler.gl exploration.

---

## 7. System Architecture
GeoPulse implements an 8-layer modular architecture:
1. Data Sources (`data_engineering/generation/`, `analytics/commercial_zoning/zone_generator.py`)
2. Data Engineering & Quality (`data_engineering/cleaning/`, `validation/`)
3. Spatial Processing & Commercial Zoning (`data_engineering/spatial/`, `analytics/commercial_zoning/`)
4. Snowflake Warehouse Layer (`snowflake/`)
5. dbt Transformation Layer (`dbt_geopulse/` — 14 SQL models + 4 custom assertions)
6. Catchment & Cannibalization Analytics (`analytics/catchment_analysis/`, `analytics/cannibalization/`)
7. Dashboard Layer (`dashboard/` — Streamlit, 7 Kepler.gl layers, 11 Plotly charts, 7 global filters)
8. Orchestration Layer (`airflow/` — `geopulse_pipeline` DAG + local runner)

---

## 8. Technology Stack
Python 3.12, Pandas 3.1.2, NumPy 2.5.5, Shapely 2.2.0, GeoPandas 1.2.1, PyProj 3.8.0, Haversine, Apache Sedona (with local spatial fallback), Snowflake (`GEOPULSE_DB`), dbt (`dbt_geopulse`), Apache Airflow 2.x, Kepler.gl 0.4.0, Plotly 7.2.0, Streamlit 1.68.0, `unittest`.

---

## 9. Dataset Description
- **`gps_mobility.csv`:** `25,152` raw pings (`22,991` valid after cleaning; `2,161` rejected, `8.59%`).
- **`store_locations.csv`:** `30` Manhattan stores (`26` active across 7 categories).
- **`commercial_zones.csv`:** `6` validated Manhattan polygons (`0.98–1.34 km²` geodesic area).
- **`detected_store_visits.csv`:** `3,487` confirmed store visits across `500` unique visitors (`22.83 min` mean dwell).
- **`cannibalization_risk_scores.csv`:** `325` deduplicated store pairs ($26 \times 25 / 2$).

---

## 10. Data Engineering Methodology
`GPSDataCleaner` and `StoreDataCleaner` enforce non-null identifiers (`user_id`, `store_id`), valid ISO-8601 timestamps, GPS horizontal accuracy ($\le 100\text{m}$), Manhattan bounding box limits (`40.70–40.82°N, -74.02 to -73.93°W`), and deduplication, outputting `data_quality_report.json` (`PASS`).

---

## 11. Spatial Processing
- **Haversine Nearest-Store Mapping:** `22,988` of `22,991` cleaned pings fall within `5.0 km` (average nearest-store distance `0.135 km`, median `0.021 km`).
- **Visit Dwell Detection:** Clusters consecutive pings $\le 50\text{m}$ from a store with duration `5–180 min`, yielding `3,487` visits.
- **Apache Sedona / Spatial Join:** Matched `17,872` proximity pairs ($\le 50\text{m}$) with `100%` Haversine consistency.

---

## 12. Footfall Analytics
Via dbt marts (`mart_store_footfall`, `mart_hourly_footfall`, `mart_daily_footfall`, `mart_zone_footfall`, `mart_store_performance`):
- **Top Store:** `STR_021` (*Roast & Bean - Midtown*) with `169` visits and `143` unique visitors (`15.38%` repeat rate).
- **Top Commercial Zone:** `ZN_001` (*Midtown / Herald Square Retail Core*) with `684` visits (`698.81 visits/km²`).
- **Whitespace Finding:** `ZN_006` (*Chelsea / Meatpacking Highline District*) currently hosts `0` active stores despite `1.12 km²` commercial footprint.

---

## 13. Catchment Analysis
Using median user origin anchors and Haversine travel distances:
- **Hyper-Local (Walkable, $\ge 50\%$ within 1 km):** `14` stores (`53.8%`).
- **District-Level:** `4` stores (`15.4%`).
- **Regional Destination:** `8` stores (`30.8%`).
- Generated `78` closed 36-vertex geodesic WGS84 rings (`1`, `3`, `5 km`) without degree distortion.

---

## 14. Overlap Analysis
At a 3 km trade radius across `325` active store pairs, `159` pairs exhibit $>50\%$ geographic catchment overlap due to dense Manhattan retail clustering (max overlap `98.56%`, IoU `0.9716` between `STR_007` and `STR_025`).

---

## 15. Cannibalization Risk Analysis
Multi-indicator weighted scoring (`Catchment Overlap 30%`, `Shared Visitors 30%`, `Proximity 15%`, `Jaccard 15%`, `Same Commercial Zone 10%`) adjusted by category/brand multipliers (`1.20×` same brand, `1.00×` same category, `0.40×` cross-category):
- **High Risk ($\ge 60$):** `3` pairs (`0.9%`): `STR_021` vs `STR_028` (`71.02` Internal Brand), `STR_017` vs `STR_025` (`61.63` Internal Brand), `STR_003` vs `STR_013` (`61.02` Direct Convenience Competition).
- **Medium Risk (`30–59.9`):** `17` pairs (`5.2%`).
- **Low Risk (`<30`):** `305` pairs (`93.8%`).
- **Store Vulnerability:** `6` High, `16` Moderate, `4` Low Vulnerability stores.

---

## 16. Dashboard Implementation
Implemented in `dashboard/` using Streamlit `1.68.0`, Kepler.gl `0.4.0`, and Plotly `7.2.0`:
- **5 Views:** Executive Overview, Footfall Analytics, Geographic Analysis, Catchment Analysis, Cannibalization Analysis.
- **7 Kepler.gl Layers:** Retail Stores, Privacy-Safe GPS Heatmap (zero `user_id` exposure), 3D Hexagons (adjustable radius), Commercial Zones, Store Catchments, Shapely Overlap Lenses, and Cannibalization Risk Arcs.
- **7 Global Filters + 11 Plotly Charts:** Synchronized filtering across Date Range, Region, Commercial Zone, Category, Store, Catchment Profile/Rings, and Risk Tier.

---

## 17. Airflow Integration
Implemented 11-task `geopulse_pipeline` DAG (`airflow/dags/geopulse_pipeline.py`), shared callables (`airflow/pipeline_tasks.py`), Docker Compose setup (`airflow/docker-compose.yml`), and native Windows end-to-end orchestrator (`airflow/run_local_pipeline.py`), verified to complete all 11 stages cleanly in `74.39s` (`data/quality/pipeline_execution_report.json`).

---

## 18. Testing and Results
All automated unit, integration, dbt SQL, Airflow DAG, and Streamlit `AppTest` suites achieved a **100% pass rate** (`tests/`). See [testing_report.md](file:///c:/Users/yash/geoplus/documentation/testing_report.md) for the complete test matrix.

---

## 19. Challenges Faced
1. **Planar Degree Distortion:** Solved via WGS84 spherical trigonometry buffers and geodesic spherical-excess area calculation.
2. **SQLite Date Truncation in dbt Local Runner:** Solved by rewriting `CAST(x AS DATE)` to `DATE(x)` in `dbt_geopulse/local_runner.py`, restoring all 7 calendar dates (`2026-11-01`–`2026-11-07`) and real weekday/weekend lift ratios.
3. **Kepler.gl 0.4.0 Export API:** Migrated from `_repr_html_()` to `export_map_html` with free MapLibre `dark-matter` basemaps.
4. **Native Windows Airflow Limitation:** Resolved by pairing standard Airflow DAGs + Docker Compose with `airflow/run_local_pipeline.py`.

---

## 20. Project Limitations
- Synthetic 7-day dataset without actual store POS financial revenue; cannibalization reflects mobility overlap risk, not verified sales loss.
- Live Snowflake cloud upload and `dbt-snowflake` remote execution are documented as `BLOCKED` pending external Snowflake credentials.
- Automated Chrome DevTools screenshot capture was unavailable because Chrome remote debugging (`DevToolsActivePort`) was inactive.

---

## 21. Future Scope
- Integrate real POS transaction elasticity to calibrate cannibalization weights.
- Add automated retail expansion suitability scoring (`ZN_006` Chelsea whitespace).
- Scale ingestion to Kafka + Spark Structured Streaming with live Snowflake + Airflow Cloud Composer deployment.

---

## 22. Conclusion
GeoPulse delivers a cohesive, tested, privacy-aware, and reproducible retail geospatial analytics platform ready for demonstration and academic/technical evaluation.

---

## 23. References
- GeoPulse Architecture, Data Dictionary, Methodology & Phase Audit Reports (`documentation/*.md`).
- Apache Sedona, dbt Core, Apache Airflow 2.x, Kepler.gl (`kepler.gl`), and WGS84 Great-Circle / Spherical Excess Geodesic Geometry references.
