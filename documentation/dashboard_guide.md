# GeoPulse — Dashboard Guide

> **Document:** Comprehensive Dashboard Reference  
> **Project:** GeoPulse — Hyper-Local Retail Mobility Analytics  
> **Framework:** Streamlit `1.68.0` + Kepler.gl `0.4.0` + Plotly `7.2.0`  
> **Last Updated:** December 9, 2026  

---

## 1. Dashboard Sections

| Section | Module | Purpose & Key Elements |
|---|---|---|
| **Executive Overview** | `dashboard/pages/overview.py` | Portfolio health at a glance: 6 KPI cards, Top Stores & Zones bar charts, embedded Kepler.gl overview map, and top-10 store/zone leaderboards. |
| **Footfall Analytics** | `dashboard/pages/footfall.py` | Temporal demand patterns: Hourly diurnal curve with peak-hour callout, Daily trend (`2026-11-01`–`2026-11-07`), Store comparison, Weekday vs. Weekend daily average comparison, and Peak-Hour table. |
| **Geographic Analysis** | `dashboard/pages/geographic_analysis.py` | Full interactive Kepler.gl 7-layer WebGL explorer with individual layer checkboxes, adjustable Hexagon Radius slider (`0.10–1.00 km`), feature counters, and `.html` map export. |
| **Catchment Analysis** | `dashboard/pages/catchment_analysis.py` | Trade area reach: Profile breakdown (`Hyper-Local`, `District-Level`, `Regional Destination`), Distance Band bar chart, Visitor-Origin Zone chart, Stacked Catchment % chart, and Kepler.gl Catchment & Overlap map. |
| **Cannibalization Analysis** | `dashboard/pages/cannibalization.py` | Competitive risk intelligence: Risk tier donut (`High / Medium / Low`), Overlap vs. Shared Visitors scatter, Factor Decomposition stacked bar chart, Kepler.gl Risk Arc map, and Store Vulnerability scorecard. |

---

## 2. KPI Definitions & Data Sources

| KPI Card | Calculation Formula | Unfiltered Baseline | Authoritative Data Source |
|---|---|---|---|
| **Active Stores** | Count of distinct active `store_id` in filtered `stores` | `26` | `store_zone_mapping.csv` (`store_status == 'active'`) |
| **Total Visits** | Count of confirmed visit rows (`dwell >= 5 min`, radius $\le 50\text{m}$) | `3,487` | `visit_zone_mapping.csv` (1:1 with `mart_store_footfall.csv`) |
| **Unique Visitors** | Count of distinct `user_id` across filtered visits | `500` | `visit_zone_mapping.csv` / `detected_store_visits.csv` |
| **Commercial Zones** | Count of distinct `zone_id` polygons in filtered scope | `6` | `commercial_zones.csv` |
| **Avg Dwell Time** | Mean `dwell_time_minutes` across filtered visits | `22.83 min` | `visit_zone_mapping.csv` |
| **High-Risk Store Pairs** | Count of store pairs with `cannibalization_risk_score >= 60.0` | `3` | `cannibalization_risk_scores.csv` |

---

## 3. Kepler.gl 7-Layer Map Reference

1. **`retail_stores` (Point):** Store coordinates colored by `store_category`, scaled by `total_visits`. Tooltips: Store Name, ID, Category, Commercial Zone, Total Visits, Unique Visitors.
2. **`gps_mobility_heatmap` (Heatmap):** Aggregated ~11m spatial grid (`round(lat, 4), round(lon, 4)`) weighted by `observation_count`. Strictly excludes `user_id` and `location_id`. Clearly labeled *"Aggregated Mobility Observations (Not Confirmed Visits)"*.
3. **`footfall_hexagons` (3D Hexagon):** Confirmed store visit counts binned into adjustable hexagons (`worldUnitSize` slider `0.10–1.00 km`).
4. **`commercial_zones` (GeoJSON/WKT Polygon):** 6 Manhattan commercial districts colored by `total_visits`. Tooltips: Zone Name, ID, Type, Store Count, Total Visits, Unique Visitors.
5. **`store_catchments` (GeoJSON/WKT Polygon):** Geodesic buffers at 1 km (`primary`), 3 km (`secondary`), and 5 km (`tertiary`) colored by tier. Tooltips: Store ID, Name, Catchment Category, Area ($\text{km}^2$), Unique Visitors, Total Visits.
6. **`catchment_overlap` (GeoJSON/WKT Polygon):** Exact Shapely geometric intersection lenses of overlapping 3 km store buffers colored by `intersection_over_union`. Tooltips: Store A, Store B, Intersection Area, Store A/B Overlap %, IoU.
7. **`cannibalization_risk` (Arc):** Pairwise arcs connecting Store A and Store B colored and sized by `cannibalization_risk_score`. Tooltips: Store A, Store B, Distance, Overlap %, Shared Visitors, Jaccard Similarity, Risk Score, Risk Tier. Includes explicit notice: *"Mobility-based potential cannibalization risk (not proven sales loss)."*

---

## 4. Global Interactive Filters

All 7 sidebar filters invoke `apply_filters()` (`dashboard/components/filters.py`) to update KPIs, charts, tables, and map layers together:
- **Date Range** (`2026-11-01` – `2026-11-07`)
- **Geographic Region** (`Midtown`, `Union Square / Flatiron`, `Upper East Side`, `SoHo`, `Financial District`, `Chelsea / Meatpacking`)
- **Commercial Zone** (`ZN_001` – `ZN_006`, `UNZONED`)
- **Store Category** (7 categories)
- **Store** (26 active stores; single-store selection shows all 25 peer overlap/risk pairs for that store)
- **Catchment Category & Buffer Rings** (`Hyper-Local`, `District-Level`, `Regional Destination`; `1 km`, `3 km`, `5 km`)
- **Cannibalization Risk Tier** (`High Risk`, `Medium Risk`, `Low Risk`)
