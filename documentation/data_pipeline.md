# GeoPulse — Data Pipeline Documentation

> **Document:** End-to-End Data Pipeline & Orchestration Guide  
> **Project:** GeoPulse — Hyper-Local Retail Mobility Analytics  
> **Orchestrator:** Apache Airflow (`geopulse_pipeline` DAG) + Local Pipeline Runner  
> **Last Updated:** December 9, 2026  

---

## 1. Pipeline Overview

The GeoPulse pipeline transforms raw anonymized GPS observations, retail store footprints, and commercial zone boundaries into certified analytics marts, store catchment models, cannibalization risk scores, and interactive Kepler.gl map layers across **11 sequential tasks**:

```text
1. validate_input_datasets
         │
         ▼
2. preprocess_gps_data (GPSDataCleaner + StoreDataCleaner + Quality Report)
         │
         ▼
3. execute_spatial_processing (NearestStoreMapper + StoreVisitDetector + SedonaProcessor)
         │
         ▼
4. prepare_commercial_zoning (ZoneGenerator/Validator + StoreZoneMapper + VisitZoneMapper + ZoneSummarizer)
         │
         ▼
5. run_dbt_transformations (14 ANSI SQL models + 4 custom SQL assertions)
         │
         ▼
6. run_footfall_analytics (Verify store, hourly, daily, zone & performance marts)
         │
         ▼
7. run_catchment_analysis (Distance bands, visitor origins, summary, geodesic polygons)
         │
         ▼
8. run_catchment_overlap (Pairwise circular lens intersection & IoU)
         │
         ▼
9. run_cannibalization_analysis (Shared visitors, risk scoring, vulnerability summary & insights)
         │
         ▼
10. validate_analytical_outputs (Cross-dataset grain & visit conservation gate)
         │
         ▼
11. prepare_dashboard_datasets (Cache clear, schema/bounds validation, KPI & 7 map layer prep)
```

---

## 2. Stage-by-Stage Inputs, Processing, and Outputs

| Stage | Task ID | Inputs | Core Processing Logic | Outputs Produced |
|---|---|---|---|---|
| **1** | `validate_input_datasets` | `data/raw/gps_mobility.csv`, `data/reference/store_locations.csv` | Checks file existence, non-emptiness, schema, unique `store_id`, WGS84 bounds, timestamp parseability | Validation metadata |
| **2** | `preprocess_gps_data` | Raw GPS (`25,152` rows), Raw Stores (`30` rows) | Removes missing IDs, invalid timestamps, accuracy $> 100\text{m}$, out-of-bounds NYC coordinates, duplicates | `cleaned_gps_mobility.csv` (`22,991`), `cleaned_store_locations.csv` (`30`), `rejected_*`, `data_quality_report.json` |
| **3** | `execute_spatial_processing` | Cleaned GPS & Stores | Vectorized Haversine distance, 5 km nearest-store mapping, visit dwell detection ($\le 50\text{m}$, $5–180\text{m}$), Sedona/local spatial join | `nearest_store_mapping.csv` (`22,991`), `detected_store_visits.csv` (`3,487`), `sedona_spatial_results/` |
| **4** | `prepare_commercial_zoning` | `detected_store_visits.csv`, `cleaned_store_locations.csv` | Validates 6 non-overlapping WGS84 Manhattan zone polygons; ray-casting point-in-polygon store & visit assignment | `commercial_zones.csv/.geojson` (`6`), `store_zone_mapping.csv` (`30`), `visit_zone_mapping.csv` (`3,487`), `commercial_zone_summary.csv` (`6`) |
| **5** | `run_dbt_transformations` | Phase 2 & 3 processed CSVs | Executes 5 Staging, 4 Intermediate, and 5 Mart models in topological order + 4 custom SQL tests (`DbtLocalRunner`); checks Snowflake/dbt CLI availability | `data/processed/marts/*.csv` (5 certified marts) |
| **6** | `run_footfall_analytics` | `data/processed/marts/*.csv` | Verifies unique store/zone grain and visit conservation across store and daily marts | Verified mart metrics (`3,487` visits) |
| **7** | `run_catchment_analysis` | `detected_store_visits.csv`, `cleaned_gps_mobility.csv`, `cleaned_store_locations.csv` | Estimates median user origin anchors; classifies 0–1, 1–3, 3–5, >5 km bands; generates 36-vertex WGS84 buffer polygons | `distance_based_catchment.csv`, `visitor_origin_catchment.csv`, `store_catchment_summary.csv`, `store_catchment_geometries/` (`78` rings) |
| **8** | `run_catchment_overlap` | `cleaned_store_locations.csv` | Computes circular lens intersection area, asymmetric overlap %, and IoU across all `325` active store pairs | `catchment_overlap.csv` (`325` pairs) |
| **9** | `run_cannibalization_analysis` | `detected_store_visits.csv`, `catchment_overlap.csv`, `store_zone_mapping.csv` | Computes shared visitors, Jaccard similarity, 5-indicator composite score with category/brand multipliers, store vulnerability | `shared_visitor_analysis.csv`, `cannibalization_risk_scores.csv`, `store_cannibalization_summary.csv`, `phase4_business_insights.md` |
| **10** | `validate_analytical_outputs` | All processed CSVs & marts | Verifies exact visit conservation (`detected == zoned == mart_sum == 3,487`), store count (`26`), pair count (`325`) | Integrity gate `PASS` |
| **11** | `prepare_dashboard_datasets` | All Phase 2–4 outputs | Invalidates TTL cache, reloads & validates dashboard bundle, strips `user_id` from GPS bins, builds 7 Kepler.gl layers | `pipeline_execution_report.json`; dashboard ready |

---

## 3. Execution Commands

### Native Windows / Local Execution
```powershell
& 'c:\Users\yash\geoplus\.venv\Scripts\python.exe' airflow/run_local_pipeline.py
```

### Apache Airflow (Docker / Linux / WSL2)
```bash
docker compose -f airflow/docker-compose.yml up -d
```
Trigger DAG `geopulse_pipeline` from the Airflow UI at `http://localhost:8080` or via CLI:
```bash
airflow dags trigger geopulse_pipeline
```
