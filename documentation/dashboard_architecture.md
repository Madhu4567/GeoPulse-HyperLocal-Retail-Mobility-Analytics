# GeoPulse – Phase 5 Dashboard Architecture

**Document:** Dashboard Architecture Specification  
**Project:** GeoPulse – Hyper-Local Retail Mobility Analytics  
**Phase:** Phase 5 (Kepler.gl Interactive Geospatial Dashboard)  
**Date:** December 2026  

---

## 1. Architectural Overview

The GeoPulse Dashboard is designed as a modular, three-tier visualization platform built on **Streamlit**, **Kepler.gl**, and **Plotly**, consuming certified analytical datasets produced in Phases 2–4:

```text
Phase 2–4 Outputs (CSV / GeoJSON / dbt Marts)
       │
       ▼
dashboard/data/ (data_loader.py, data_validator.py, data_cache.py)
  - Schema & coordinate validation (WGS84)
  - Privacy-preserving GPS grid aggregation (user_id stripped)
  - In-memory TTL caching (300s)
       │
       ▼
dashboard/components/filters.py (FilterState + apply_filters)
  - Date Range, Store, Store Category, Commercial Zone,
    Catchment Profile & Rings, Cannibalization Risk, Geographic Region
       │
       ├──────────────────────────────────────┐
       ▼                                      ▼
dashboard/maps/ (Kepler.gl Engine)     dashboard/components/ (KPIs & Plotly)
  - 7 Geospatial Map Layers              - 6 Dynamic Portfolio KPI Cards
  - Tooltips & Cartographic Styling      - 11 Interactive Plotly Charts
  - Standalone HTML Export               - Data Health & Risk Disclaimers
       │                                      │
       └──────────────────┬───────────────────┘
                          ▼
               dashboard/app.py + pages/
         (5 Interactive Analytical Sections)
```

---

## 2. Module Breakdown

| Directory / File | Responsibility |
|---|---|
| `dashboard/app.py` | Main Streamlit entry point, CSS injection, refresh button, sidebar filter integration, and 5-page router. |
| `dashboard/data/data_loader.py` | Loads all 15 tabular datasets and 2 GeoJSON assets; aggregates raw GPS pings into anonymous ~11m spatial grid bins. |
| `dashboard/data/data_validator.py` | Enforces required columns, WGS84 coordinate bounds (`[-90, 90]`, `[-180, 180]`), and valid WKT `POLYGON` strings. |
| `dashboard/data/data_cache.py` | Framework-agnostic 300-second TTL cache enabling fast interactive reloads and headless unit testing. |
| `dashboard/components/filters.py` | Global `FilterState` and `apply_filters()` mutating KPIs, charts, tables, and map layers identically. |
| `dashboard/components/kpi_cards.py` | Computes exact portfolio KPIs from filtered datasets with zero hardcoded figures. |
| `dashboard/components/charts.py` | 11 theme-consistent Plotly visualizations covering footfall, hourly/daily trends, catchment bands, and risk decomposition. |
| `dashboard/components/map_layers.py` | Prepares all 7 Kepler.gl geospatial DataFrames, including Shapely polygon intersections for overlapping catchment lenses. |
| `dashboard/components/navigation.py` | Renders GeoPulse header branding, refresh card, dataset health diagnostics, and global sidebar filters. |
| `dashboard/maps/layer_config.py` | Defines Kepler.gl visual channels, qualitative/sequential color scales, and tooltip field mappings. |
| `dashboard/maps/kepler_config.py` | Generates full Kepler.gl `v1` config JSON centered on Manhattan (`dark` basemap). |
| `dashboard/maps/map_generator.py` | Instantiates `KeplerGl`, auto-calculates viewport zoom/center, renders HTML for Streamlit, and supports `.html` export. |
| `dashboard/pages/*.py` | Dedicated views: `overview.py`, `footfall.py`, `geographic_analysis.py`, `catchment_analysis.py`, `cannibalization.py`. |

---

## 3. Kepler.gl 7-Layer Geospatial Specification

| # | Layer ID | Geometry Type | Source Dataset | Visual Encoding | Key Tooltip Fields |
|---|---|---|---|---|---|
| 1 | `retail_stores` | Point | `store_zone_mapping.csv` + `mart_store_footfall.csv` | Color = Category, Size = Total Visits | Store Name, ID, Category, Zone, Total Visits, Unique Visitors |
| 2 | `gps_mobility_heatmap` | Heatmap | `cleaned_gps_mobility.csv` (Aggregated ~11m grid) | Weight = Observation Count | Observation Count, Data Source Label |
| 3 | `footfall_hexagons` | 3D Hexagon | `visit_zone_mapping.csv` (Confirmed Visits) | Height & Color = Visit Count | Visit Count, Unique Visitors |
| 4 | `commercial_zones` | WKT Polygon | `commercial_zones.csv` + `mart_zone_footfall.csv` | Fill = Total Zone Visits | Zone Name, ID, Type, Store Count, Visits, Unique Visitors |
| 5 | `store_catchments` | WKT Polygon | `store_catchment_geometries.csv` + `store_catchment_summary.csv` | Color = Catchment Tier (`1/3/5 km`) | Store ID, Catchment Category, Area ($\text{km}^2$), Unique Visitors, Visits |
| 6 | `catchment_overlap` | WKT Intersection Polygon | `catchment_overlap.csv` + Shapely Lens Intersection | Fill = IoU Intensity | Store A, Store B, Intersection Area, Overlap % (A & B), IoU |
| 7 | `cannibalization_risk` | Arc (Store A $\leftrightarrow$ B) | `cannibalization_risk_scores.csv` | Color & Width = Risk Score (`0–100`) | Store A, Store B, Distance, Overlap %, Shared Visitors, Jaccard, Score, Tier |

---

## 4. Privacy & Performance Safeguards

1. **No Trajectory Exposure:** `data_loader.py` reads `cleaned_gps_mobility.csv` using `usecols=["timestamp", "latitude", "longitude"]`, explicitly discarding `user_id` and `location_id` before grouping into anonymous spatial grid cells (`round(4)` degrees $\approx 11\text{m}$).
2. **Aggregated Browser Payloads:** Instead of sending 22,991 individual GPS rows to the WebGL client, Kepler.gl receives spatially binned counts, cutting DOM/WebGL payload size while preserving spatial density accuracy.
3. **Date-Grain Integrity:** Because Phase 3's SQLite local runner coerced `visit_date` strings into integer `2026` inside `mart_daily_footfall.csv`, time-series and Date Range filtering query exact ISO dates (`2026-11-01` to `2026-11-07`) from `visit_zone_mapping.csv` (3,487 verified visits) while preserving exact parity (`total_visits = 3,487`, `unique_visitors = 500`, `avg_dwell = 22.83 min`).
