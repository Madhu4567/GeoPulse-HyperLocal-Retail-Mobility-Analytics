# 📍 GeoPulse — Hyper-Local Retail Mobility Analytics

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Airflow](https://img.shields.io/badge/Orchestration-Apache%20Airflow-017CEE.svg)](https://airflow.apache.org/)
[![dbt](https://img.shields.io/badge/Transform-dbt-FF694B.svg)](https://www.getdbt.com/)
[![Snowflake](https://img.shields.io/badge/Warehouse-Snowflake-29B5E8.svg)](https://www.snowflake.com/)
[![Kepler.gl](https://img.shields.io/badge/Geospatial-Kepler.gl-12939A.svg)](https://kepler.gl/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 1. Project Introduction
**GeoPulse** is an end-to-end hyper-local retail mobility analytics platform that transforms anonymized GPS mobility streams, retail store footprints, and commercial district polygons into actionable business intelligence across Manhattan, New York City (`WGS84 / EPSG:4326`).

## 2. Problem Statement
Multi-location retailers struggle to measure true customer travel behavior from raw GPS telemetry without risking privacy leaks or over-counting passing pedestrians as store visitors. Furthermore, rapid urban expansion creates overlapping store trade areas where sister stores or direct competitors risk cannibalizing the same customer pool.

## 3. Project Objectives
- Clean and validate raw anonymized GPS pings while quarantining malformed/out-of-bounds records.
- Distinguish **raw GPS presence** from **confirmed store visits** using Haversine proximity ($\le 50\text{m}$) and dwell duration ($5–180\text{ min}$).
- Map retail stores and visits onto validated commercial zoning polygons without double-counting.
- Transform visit streams into certified Staging, Intermediate, and Mart analytical tables via dbt.
- Delineate store catchment bands, compute geodesic overlap lens areas (IoU), and score mobility-based cannibalization risk.
- Orchestrate the complete 11-stage workflow with Apache Airflow and serve insights via an interactive Kepler.gl + Plotly dashboard.

## 4. Main Features
- **Automated Data Quality Gate:** Cleans `25,152` raw GPS pings into `22,991` valid observations and isolates `2,161` audited rejections (`8.59%`).
- **Spatial Processing & Visit Dwell Engine:** Computes vectorized Haversine distances, 5 km nearest-store assignments, Apache Sedona / local fallback spatial proximity joins, and `3,487` confirmed store visits across `500` unique anonymized patrons.
- **Commercial Zoning & dbt Marts:** 6 non-overlapping Manhattan zone polygons + 14 ANSI SQL dbt models (`staging`, `intermediate`, `marts`) verified by 4 custom SQL assertions.
- **Catchment & Cannibalization Intelligence:** Classifies `26` active stores (*14 Hyper-Local, 4 District-Level, 8 Regional Destination*), generates `78` geodesic polygon rings (`1/3/5 km`), and scores `325` store pairs (`3` High Risk, `17` Medium Risk, `305` Low Risk).
- **Interactive Kepler.gl + Plotly Dashboard:** 7 geospatial WebGL layers (with ~11m spatial grid privacy aggregation), 11 Plotly charts, 7 global interactive filters, and 5 analytical pages.
- **Apache Airflow Orchestration:** 11-stage `geopulse_pipeline` DAG with retry policies, failure callbacks, strict validation gates, and native Windows local orchestrator.

## 5. Technology Stack
| Layer | Technologies |
|---|---|
| **Data Processing** | Python 3.12, Pandas 3.1.2, NumPy 2.5.5 |
| **Geospatial** | Haversine Formula, Apache Sedona, Shapely 2.2.0, GeoPandas 1.2.1, PyProj 3.8.0 |
| **Warehousing & SQL** | Snowflake (`GEOPULSE_DB` DDL & Loaders), dbt (`dbt_geopulse` + local SQLite runner) |
| **Orchestration** | Apache Airflow 2.x (`geopulse_pipeline` DAG, Docker Compose, local runner) |
| **Visualization** | Kepler.gl 0.4.0, Plotly 7.2.0, Streamlit 1.68.0 |
| **Testing & Reporting** | `unittest` / `pytest`, `python-pptx` |

## 6. System Architecture
```text
GPS Mobility + Retail Stores + Commercial Zones (Manhattan, WGS84)
        │
        ▼
[Data Cleaning & Validation] ──► data/rejected/ + data_quality_report.json
        │
        ▼
[Haversine + Visit Dwell Detection + Apache Sedona Spatial Joins]
        │
        ▼
[Commercial Zoning (Point-in-Polygon)] ──► [Snowflake Warehouse (GEOPULSE_DB)]
        │
        ▼
[dbt Transformations (5 Staging → 4 Intermediate → 5 Marts)]
        │
        ├──► [Catchment & Geodesic Overlap Engine (78 rings, 325 pairs)]
        ├──► [Shared Visitor & Cannibalization Risk Engine]
        │
        ▼
[Kepler.gl (7 Layers) + Plotly (11 Charts) + Streamlit Dashboard]
        ▲
        └──── Orchestrated by Apache Airflow (geopulse_pipeline) ────
```
See [documentation/system_architecture.md](documentation/system_architecture.md) for full details and Mermaid diagrams.

## 7. Data Pipeline Workflow
The `geopulse_pipeline` workflow executes 11 dependency-ordered stages:
1. `validate_input_datasets` → 2. `preprocess_gps_data` → 3. `execute_spatial_processing` → 4. `prepare_commercial_zoning` → 5. `run_dbt_transformations` → 6. `run_footfall_analytics` → 7. `run_catchment_analysis` → 8. `run_catchment_overlap` → 9. `run_cannibalization_analysis` → 10. `validate_analytical_outputs` → 11. `prepare_dashboard_datasets`.

## 8. Repository Structure
```text
geoplus/
├── airflow/                  # geopulse_pipeline DAG, pipeline_tasks.py, run_local_pipeline.py, docker-compose.yml
├── analytics/
│   ├── commercial_zoning/    # Zone generator, geodesic validator, store/visit mapping, summary
│   ├── catchment_analysis/   # Distance bands, origin attribution, scorecard, geodesic rings, overlap
│   └── cannibalization/      # Pair generation, shared visitors, risk scoring, vulnerability, insights
├── config/                   # Centralized study area, spatial thresholds & path settings
├── dashboard/                # Streamlit app.py, 5 pages, 7 Kepler.gl layers, 11 Plotly charts, 7 filters
├── data/                     # raw/, reference/, processed/ (incl. marts/), rejected/, quality/
├── data_engineering/         # Synthetic generators, cleaners, Haversine, nearest store, dwell detector, Sedona
├── dbt_geopulse/             # 14 dbt SQL models, 4 custom tests, profiles.yml.example, local_runner.py
├── documentation/            # Audits, architecture, data dictionary, guides, phase & final reports
├── reports/                  # Presentation slides (GeoPulse_Final_Presentation.pptx)
├── snowflake/                # Snowflake connection manager, schemas.sql, batch data loaders
├── tests/                    # Automated unit, integration, pipeline & dashboard test suite
├── AI_README.md              # Permanent project memory & session state tracker
├── README.md                 # Project overview & setup guide
└── requirements.txt          # Python package dependencies
```

## 9. Installation Instructions
```powershell
git clone https://github.com/Madhu4567/GeoPulse-HyperLocal-Retail-Mobility-Analytics.git
cd geoplus
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 10. Configuration Instructions
1. Copy `.env.example` to `.env` if connecting to Snowflake or custom Mapbox tiles:
   ```powershell
   copy .env.example .env
   ```
2. Optional keys inside `.env`:
   - `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, `SNOWFLAKE_DATABASE`, `SNOWFLAKE_WAREHOUSE`, `SNOWFLAKE_ROLE`
   - `MAPBOX_API_KEY` (optional; Kepler.gl automatically defaults to free MapLibre `dark-matter` basemaps when omitted).
3. For dbt Snowflake profiles, copy `dbt_geopulse/profiles.yml.example` to `dbt_geopulse/profiles.yml`.

## 11. How to Run the Project (End-to-End)
Execute the complete 11-stage workflow locally (recommended on Windows):
```powershell
& 'c:\Users\yash\geoplus\.venv\Scripts\python.exe' airflow/run_local_pipeline.py
```

## 12. How to Run the Apache Airflow Pipeline
- **Local Windows / Python Runner:**
  ```powershell
  & 'c:\Users\yash\geoplus\.venv\Scripts\python.exe' airflow/run_local_pipeline.py
  ```
- **Full Airflow Webserver + Scheduler (Docker Desktop / Linux / WSL2):**
  ```bash
  docker compose -f airflow/docker-compose.yml up -d
  # Open http://localhost:8080 and trigger DAG: geopulse_pipeline
  ```

## 13. How to Run the Dashboard
```powershell
& 'c:\Users\yash\geoplus\.venv\Scripts\streamlit.exe' run dashboard/app.py
```
Open `http://localhost:8501` in your browser. See [documentation/demo_guide.md](documentation/demo_guide.md) for the live presentation walkthrough.

## 14. Testing Instructions
Run the entire automated test suite (Data Engineering, Commercial Zoning, dbt Models, Catchment, Cannibalization, Dashboard & Airflow Integration):
```powershell
& 'c:\Users\yash\geoplus\.venv\Scripts\python.exe' -m unittest discover -s tests -v
```

## 15. Visual Verification & Outputs
- Interactive Kepler.gl standalone maps can be exported directly from the **Geographic Analysis** dashboard view (`Export Interactive Kepler.gl Map (.html)`).
- Live UI verification was executed via Streamlit `AppTest` across all 5 sections and HTTP `200` server checks on `http://localhost:8501`. *(Note: Automated Chrome DevTools screenshot capture requires enabling remote debugging in Chrome; no static screenshots are committed to the repo).*

## 16. Project Limitations
- **Synthetic Data Scope:** Data represents a 7-day Manhattan simulation (`Nov 1–7, 2026`, `500` users, `30` stores); cannibalization scores reflect mobility friction rather than observed POS revenue loss.
- **Snowflake Credentials:** Warehouse DDL and loaders are verified locally, while live cloud execution remains pending external Snowflake credentials.
- **Native Windows Airflow:** Apache Airflow daemons require Linux/WSL2/Docker; Windows users execute the identical 11-task graph via `airflow/run_local_pipeline.py`.

## 17. Future Improvements
- Integrate live POS transaction data to validate mobility-based cannibalization against actual sales elasticity.
- Implement retail whitespace expansion scoring (e.g., evaluating underserved `ZN_006` Chelsea / Meatpacking District).
- Deploy real-time streaming GPS ingestion (Kafka + Spark Structured Streaming) with scheduled Airflow sensors.

## 18. Team Contributions
- **Module 1 (Data Engineering & Spatial Processing):** Synthetic GPS & store generation, data cleaning/quality auditing, Haversine nearest-store mapping, visit dwell detection, Apache Sedona joins, Snowflake integration.
- **Module 2 (Analytics & Visualization):** Commercial zoning, dbt SQL transformations, store catchment modeling, lens overlap, cannibalization risk scoring, Kepler.gl + Plotly interactive dashboard.
- **Module 3 (Shared):** Apache Airflow orchestration (`geopulse_pipeline`), end-to-end integration testing, technical documentation, and final presentation. See [documentation/team_contributions.md](documentation/team_contributions.md).

## 19. Documentation Index
- [System Architecture](documentation/system_architecture.md)
- [Data Dictionary](documentation/data_dictionary.md)
- [Data Pipeline](documentation/data_pipeline.md)
- [Dashboard Guide](documentation/dashboard_guide.md)
- [Demo Guide](documentation/demo_guide.md)
- [Testing Report](documentation/testing_report.md)
- [Final Project Report](documentation/final_project_report.md)
- [Team Contributions](documentation/team_contributions.md)
- [Phase 6 Report](documentation/phase6_report.md)
- [Final Presentation](documentation/final_presentation.md)
