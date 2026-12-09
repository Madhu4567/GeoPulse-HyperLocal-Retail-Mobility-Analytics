# GeoPulse — System Architecture

> **Version:** 2.0 (Production As-Built)  
> **Original Design Date:** 2026-11-15 | **Last Updated:** 2026-12-09  
> **Status:** Complete across Phases 1–7  

---

## 1. Architecture Overview

GeoPulse follows a modular **8-layer architecture** transforming anonymized GPS mobility observations, retail store footprints, and commercial zone boundaries across Manhattan, NYC (`WGS84 / EPSG:4326`) into interactive geospatial intelligence:

```text
Data Sources → Data Engineering → Spatial Processing → Commercial Zoning
    → Snowflake Warehouse → dbt Transformation → Catchment & Cannibalization Analytics
    → Kepler.gl & Plotly Dashboard ← Orchestrated by Apache Airflow (geopulse_pipeline)
```

---

### Layer 1 — Data Source Layer
- **Purpose:** Provide synthetic anonymized GPS pings, retail store coordinates, and commercial zoning polygons across Manhattan (`40.70–40.82°N, -74.02 to -73.93°W`).
- **Artifacts:** `data/raw/gps_mobility.csv` (`25,152` pings, `500` users, `501` injected quality anomalies), `data/reference/store_locations.csv` (`30` stores, `26` active), `data/reference/commercial_zones.csv` & `.geojson` (`6` zones).
- **Modules:** `data_engineering/generation/gps_generator.py`, `store_generator.py`, `analytics/commercial_zoning/zone_generator.py`.

### Layer 2 — Data Engineering Layer
- **Purpose:** Clean, validate, deduplicate, and enforce WGS84 coordinate bounds, GPS accuracy ($\le 100\text{m}$), ISO-8601 timestamps, and categorical enums, routing invalid rows to `data/rejected/`.
- **Outputs:** `cleaned_gps_mobility.csv` (`22,991` valid), `cleaned_store_locations.csv` (`30` valid), `rejected_gps_records.csv` (`2,161`), `data_quality_report.json`.
- **Modules:** `data_engineering/cleaning/gps_cleaner.py`, `store_cleaner.py`, `data_engineering/validation/data_quality.py`.

### Layer 3 — Spatial Processing & Commercial Zoning Layer
- **Purpose:** Vectorized Haversine distance computation, 5 km nearest-store mapping, spatiotemporal visit dwell detection ($\le 50\text{m}$, $\ge 2$ pings, $5–180\text{ min}$ dwell), Apache Sedona / local fallback spatial proximity joins, geodesic polygon area integration, and point-in-polygon zone mapping.
- **Outputs:** `nearest_store_mapping.csv` (`22,991`), `detected_store_visits.csv` (`3,487`), `sedona_spatial_results/` (`17,872` proximity pairs), `store_zone_mapping.csv` (`30`), `visit_zone_mapping.csv` (`3,487`), `commercial_zone_summary.csv` (`6`).
- **Modules:** `data_engineering/spatial/*.py`, `analytics/commercial_zoning/*.py`.

### Layer 4 — Snowflake Cloud Data Warehouse Layer
- **Purpose:** Medallion warehouse (`GEOPULSE_DB`) with `RAW`, `STAGING`, `PROCESSED`, and `ANALYTICS` schemas.
- **Modules:** `snowflake/connection.py`, `snowflake/load_data.py`, `snowflake/schemas.sql`, `documentation/sql/snowflake_schema.sql`.
- **Status Note:** DDL and idempotent loaders are implemented and validated locally; live warehouse uploads require `.env` Snowflake credentials.

### Layer 5 — dbt Transformation Layer
- **Purpose:** Execute 14 ANSI SQL models across `staging/` (5), `intermediate/` (4), and `marts/` (5), validated by 4 custom SQL test assertions.
- **Modules:** `dbt_geopulse/models/**`, `dbt_geopulse/tests/*.sql`, `dbt_geopulse/local_runner.py`.
- **Outputs:** `data/processed/marts/` (`mart_store_footfall.csv`, `mart_hourly_footfall.csv`, `mart_daily_footfall.csv`, `mart_zone_footfall.csv`, `mart_store_performance.csv`).

### Layer 6 — Catchment & Cannibalization Analytics Layer
- **Purpose:** User origin anchor estimation, 4 distance bands (`0–1`, `1–3`, `3–5`, `>5 km`), geodesic 36-vertex buffer rings (`1`, `3`, `5 km`), circular lens intersection & IoU (`325` pairs), shared visitor Jaccard matrix, and 5-indicator composite cannibalization risk scoring.
- **Modules:** `analytics/catchment_analysis/*.py`, `analytics/cannibalization/*.py`.

### Layer 7 — Interactive Geospatial Dashboard Layer
- **Purpose:** Web visualization via Streamlit (`1.68.0`), Kepler.gl (`0.4.0`), and Plotly (`7.2.0`) featuring 7 geospatial layers (with privacy-safe GPS spatial grid aggregation), 11 Plotly charts, 7 global interactive filters, and 5 analytical views.
- **Modules:** `dashboard/app.py`, `dashboard/data/*`, `dashboard/components/*`, `dashboard/maps/*`, `dashboard/pages/*`.

### Layer 8 — Apache Airflow Orchestration Layer
- **Purpose:** Unified 11-task DAG (`geopulse_pipeline`) with retries, failure logging, strict validation gates, and native Windows local runner fallback (`airflow/run_local_pipeline.py`).
- **Modules:** `airflow/dags/geopulse_pipeline.py`, `airflow/pipeline_tasks.py`, `airflow/run_local_pipeline.py`, `airflow/docker-compose.yml`.

---

## 2. End-to-End Architecture Diagram

```mermaid
flowchart TD
    subgraph L1["Layer 1: Data Sources"]
        GPS["GPS Mobility Generator (25,152 pings)"]
        STORES["Store Locations Generator (30 stores)"]
        ZONES["Commercial Zones Generator (6 polygons)"]
    end

    subgraph L2["Layer 2: Cleaning & Validation"]
        CLEAN["GPS & Store Cleaners"]
        QUAL["Data Quality Report & Rejected Audit"]
    end

    subgraph L3["Layer 3: Spatial & Zoning"]
        HAV["Haversine & Nearest Store"]
        VISIT["Visit Dwell Detector (3,487 visits)"]
        SEDONA["Sedona / Local Spatial Join"]
        ZONE_MAP["Point-in-Polygon Zone Mapper"]
    end

    subgraph L4_L5["Layers 4-5: Warehouse & dbt"]
        SF["Snowflake DDL & Loaders (GEOPULSE_DB)"]
        DBT["dbt Models (5 Stg -> 4 Int -> 5 Marts)"]
    end

    subgraph L6["Layer 6: Phase 4 Analytics"]
        CATCH["Catchment Analyzer & Geodesic Rings"]
        OVER["Circular Lens Overlap & IoU"]
        CANN["Shared Visitors & Risk Scoring (325 pairs)"]
    end

    subgraph L7["Layer 7: GeoPulse Dashboard"]
        DASH["Streamlit + Kepler.gl (7 Layers) + Plotly (11 Charts)"]
    end

    subgraph L8["Layer 8: Orchestration"]
        AF["Airflow DAG (geopulse_pipeline) / Local Runner"]
    end

    GPS --> CLEAN
    STORES --> CLEAN
    CLEAN --> QUAL
    CLEAN --> HAV --> VISIT --> ZONE_MAP
    CLEAN --> SEDONA
    ZONES --> ZONE_MAP
    ZONE_MAP --> DBT
    ZONE_MAP --> SF
    DBT --> CATCH --> OVER --> CANN --> DASH
    DBT --> DASH
    AF -.->|orchestrates & validates| L1
    AF -.->|orchestrates & validates| L2
    AF -.->|orchestrates & validates| L3
    AF -.->|orchestrates & validates| L4_L5
    AF -.->|orchestrates & validates| L6
    AF -.->|orchestrates & validates| L7
```

---

## 3. Security & Privacy Controls
- **No Raw Trajectory Exposure:** `dashboard/data/data_loader.py` drops `user_id` and `location_id` at read time when building `gps_mobility_heatmap`, rendering only anonymous ~11m spatial grid counts.
- **Credential Isolation:** `.env` (gitignored) stores optional Snowflake and Mapbox tokens; `config/settings.py` falls back cleanly without hardcoding secrets.
