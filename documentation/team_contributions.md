# GeoPulse — Team Contributions & Responsibility Matrix

> **Document:** Project Module Ownership & Contributions  
> **Project:** GeoPulse — Hyper-Local Retail Mobility Analytics  
> **Last Updated:** December 9, 2026  

---

## 1. Module Division Overview

GeoPulse was structured into three collaborative engineering tracks: **Module 1 (Data Engineering & Spatial Processing)**, **Module 2 (Analytics & Visualization)**, and **Module 3 (Shared Integration, Testing & Delivery)**.

---

## 2. Detailed Contribution Breakdown

### Module 1: Data Engineering & Spatial Processing
*Primary Ownership: Team Member (Data Engineering Track)*

| Area | Implemented Components | Repository Artifacts |
|---|---|---|
| **Synthetic Data Generation** | Configurable Manhattan GPS mobility stream (`25,152` pings, `500` users, `501` injected quality anomalies) and `30` multi-category stores | `data_engineering/generation/gps_generator.py`, `store_generator.py` |
| **Data Cleaning & Quality** | Null/schema/accuracy/bounds validation (`22,991` valid pings, `2,161` audited rejections) & JSON reporting | `data_engineering/cleaning/gps_cleaner.py`, `store_cleaner.py`, `validation/data_quality.py` |
| **Haversine & Nearest Store** | Vectorized great-circle distance calculator and `5 km` nearest-store proximity mapping | `data_engineering/spatial/haversine.py`, `nearest_store.py` |
| **Visit Detection** | Spatiotemporal dwell clustering ($\le 50\text{m}$ radius, $\ge 2$ pings, $5–180\text{ min}$ dwell $\rightarrow$ `3,487` visits) | `data_engineering/spatial/visit_detection.py` |
| **Apache Sedona Processing** | Dual-mode Sedona / local fallback spatial proximity join and Haversine consistency verification | `data_engineering/spatial/sedona_processor.py` |
| **Snowflake Integration** | `GEOPULSE_DB` DDL (`RAW`, `STAGING`, `PROCESSED`, `ANALYTICS`), connection manager, and idempotent batch loaders | `snowflake/connection.py`, `load_data.py`, `schemas.sql`, `documentation/sql/snowflake_schema.sql` |

---

### Module 2: Analytics & Visualization
*Primary Ownership: Kamal / Analytics & Visualization Track*

| Area | Implemented Components | Repository Artifacts |
|---|---|---|
| **Commercial Zoning** | 6 validated Manhattan zone polygons, geodesic spherical-excess area ($km^2$), ray-casting store/visit mapping | `analytics/commercial_zoning/*.py` |
| **dbt Analytics Layer** | 14 ANSI SQL models (5 Staging, 4 Intermediate, 5 Marts), 4 custom SQL test assertions, and SQLite local execution runner | `dbt_geopulse/models/**`, `dbt_geopulse/tests/*.sql`, `dbt_geopulse/local_runner.py` |
| **Store Catchment Analysis** | Median user origin estimation, 4 distance bands, origin zone attribution, 36-vertex WGS84 buffer polygons, circular lens overlap & IoU | `analytics/catchment_analysis/*.py` |
| **Cannibalization Risk Engine** | Deduplicated `325` store pairs, shared visitors & Jaccard index, 5-factor weighted scoring + category/brand multipliers, store vulnerability & insights | `analytics/cannibalization/*.py` |
| **Kepler.gl & Plotly Dashboard** | Streamlit app with 7 Kepler.gl geospatial layers, Shapely overlap lenses, 11 Plotly charts, 7 global filters, 5 interactive sections | `dashboard/**` |

---

### Module 3: Shared Responsibilities
*Joint Collaboration*

| Area | Implemented Components | Repository Artifacts |
|---|---|---|
| **Apache Airflow Orchestration** | `geopulse_pipeline` 11-task Airflow DAG, Docker/local configs, shared task callables, local orchestrator & DAG AST validator | `airflow/dags/geopulse_pipeline.py`, `airflow/pipeline_tasks.py`, `airflow/run_local_pipeline.py`, `airflow/docker-compose.yml` |
| **End-to-End & Unit Testing** | Comprehensive automated suite covering every phase and module | `tests/*.py` (`test_generation.py` through `test_airflow_pipeline.py`) |
| **Documentation & Delivery** | Requirements, architecture, data contracts, phase audits (Phases 2–5), phase reports (Phases 3–6), final report, demo guide & presentation | `README.md`, `AI_README.md`, `documentation/*.md`, `reports/GeoPulse_Final_Presentation.pptx` |
