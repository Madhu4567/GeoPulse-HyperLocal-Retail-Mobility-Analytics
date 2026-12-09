# GeoPulse — Data Dictionary

> **Document:** Complete As-Built Data Dictionary  
> **Project:** GeoPulse — Hyper-Local Retail Mobility Analytics  
> **Study Area:** Manhattan Core, New York City (`40.70–40.82°N, -74.02 to -73.93°W`)  
> **Last Updated:** 2026-12-09  

---

## 1. Global Standards & Conventions

| Property | Standard |
|---|---|
| **Coordinate Reference System** | WGS 84 (`EPSG:4326`) |
| **Latitude / Longitude Bounds** | Lat `[-90, 90]`, Lon `[-180, 180]`; Manhattan Study Box: Lat `[40.70, 40.82]`, Lon `[-74.02, -73.93]` |
| **Geometry Representation** | Well-Known Text (`POLYGON(...)`) in CSVs & `FeatureCollection` in GeoJSON |
| **Timestamps & Dates** | UTC ISO-8601 (`YYYY-MM-DDTHH:MM:SSZ`) and ISO Date (`YYYY-MM-DD`) |
| **Identifier Prefixes** | `USR_###`, `STR_###`, `ZN_###`, `VST_######`, `LOC_######` |
| **Metric Units** | Distance: km; Dwell: minutes; Area: $\text{km}^2$ (geodesic); Risk Score: `0–100` |

---

## 2. Raw & Reference Datasets (`data/raw/`, `data/reference/`)

### 2.1 `data/raw/gps_mobility.csv` (`25,152` rows)
| Column | Type | Description | Validation |
|---|---|---|---|
| `user_id` | `VARCHAR` | Anonymized device ID (`USR_0001`–`USR_0500`) | Non-null (`null` rows quarantined) |
| `timestamp` | `TIMESTAMP` | UTC observation time (`2026-11-01` – `2026-11-07`) | Valid ISO-8601 timestamp |
| `latitude` | `FLOAT` | Observation latitude (WGS84) | In `[40.70, 40.82]` after cleaning |
| `longitude` | `FLOAT` | Observation longitude (WGS84) | In `[-74.02, -73.93]` after cleaning |
| `accuracy` | `FLOAT` | Horizontal GPS accuracy (meters) | Filtered to `0 < accuracy <= 100` |
| `location_id` | `VARCHAR` | Unique ping identifier | Preserved in raw/cleaned; stripped from browser map layers |

### 2.2 `data/reference/store_locations.csv` (`30` rows; `26` active, `4` inactive)
| Column | Type | Description | Validation |
|---|---|---|---|
| `store_id` | `VARCHAR` | Primary Key (`STR_001`–`STR_030`) | Unique, non-null |
| `store_name` | `VARCHAR` | Brand & district label | Non-empty |
| `store_category` | `VARCHAR` | Retail category (7 enums: Grocery, Fashion, Electronics, Pharmacy, Convenience, Department Store, Cafe & Bakery) | Valid category enum |
| `latitude`, `longitude` | `FLOAT` | Store coordinates (WGS84) | Valid study area bounds |
| `store_status` | `VARCHAR` | `active` or `inactive` | Valid enum |

### 2.3 `data/reference/commercial_zones.csv` (`6` rows)
| Column | Type | Description |
|---|---|---|
| `zone_id` | `VARCHAR` | Primary Key (`ZN_001`–`ZN_006`) |
| `zone_name` | `VARCHAR` | Commercial corridor name (e.g., *Midtown / Herald Square Retail Core*) |
| `zone_type` | `VARCHAR` | Shopping District, Main Market, Mixed Commercial-Residential Area, Business District, Retail Complex, Local Market |
| `geometry` | `TEXT (WKT)` | Closed WGS84 `POLYGON(...)` |
| `area_sq_km` | `FLOAT` | Geodesic spherical-excess area (`0.98–1.34 km²`) |
| `created_at` | `TIMESTAMP` | UTC generation timestamp |

---

## 3. Processed Spatial & Zoning Datasets (`data/processed/`)

### 3.1 `cleaned_gps_mobility.csv` (`22,991` rows) & `nearest_store_mapping.csv` (`22,991` rows)
Adds `nearest_store_id`, `distance_km` (Haversine distance to nearest active store), and `within_distance_threshold` (`True` if $\le 5.0\text{ km}$).

### 3.2 `detected_store_visits.csv` (`3,487` rows) & `visit_zone_mapping.csv` (`3,487` rows)
| Column | Type | Description |
|---|---|---|
| `visit_id` | `VARCHAR` | Primary Key (`VST_000001`–`VST_003487`) |
| `user_id` | `VARCHAR` | Anonymized visitor (`500` unique) |
| `store_id` | `VARCHAR` | Foreign Key to active store (`26` stores) |
| `arrival_time`, `departure_time` | `TIMESTAMP` | First and last ping timestamps of visit cluster |
| `dwell_time_minutes` | `FLOAT` | Visit duration (`5.0–180.0` min, mean `22.83`) |
| `observation_count` | `INTEGER` | Consecutive pings within 50m radius ($\ge 2$) |
| `min_distance_km` | `FLOAT` | Minimum distance from store center ($\le 0.05\text{ km}$) |
| `visit_date` | `DATE` | ISO calendar date (`2026-11-01` – `2026-11-07`) |
| `zone_id`, `zone_name`, `zone_type`, `is_within_zone` | `VARCHAR / BOOL` | Added by `visit_zone_mapping.csv` preserving strict 1:1 visit grain (`2,321` zoned, `1,166` `UNZONED`) |

---

## 4. dbt Analytical Marts (`data/processed/marts/`)

| Mart Table | Primary Key / Grain | Rows | Key Metrics |
|---|---|---:|---|
| `mart_store_footfall.csv` | `store_id` | `26` | `total_visits`, `unique_visitors`, `avg_dwell_time_minutes`, `daily_avg_footfall`, `store_footfall_rank`, `repeat_visit_rate_pct` |
| `mart_hourly_footfall.csv` | `store_id, visit_date, hour_of_day` | varies (~2,000+) | `hourly_visits`, `hourly_unique_visitors`, `hourly_traffic_share_pct`, `is_peak_hour` |
| `mart_daily_footfall.csv` | `store_id, visit_date` | `182` (`26 × 7` days) | `day_of_week_name`, `is_weekend`, `daily_visits`, `daily_unique_visitors`, `daily_vs_average_ratio`, `daily_performance_tier` |
| `mart_zone_footfall.csv` | `zone_id` | `6` | `store_count`, `total_zone_visits`, `unique_visitors`, `avg_dwell_time_minutes`, `visits_per_sq_km`, `zone_vitality_rank` |
| `mart_store_performance.csv` | `store_id` | `26` | `total_footfall`, `peak_hour`, `weekday_visits`, `weekend_visits`, `weekend_lift_ratio`, `portfolio_rank`, `category_rank` |

---

## 5. Catchment & Cannibalization Datasets (`data/processed/`)

- **`distance_based_catchment.csv` (`87` rows):** Store $\times$ Distance Band (`Primary 0–1km`, `Secondary 1–3km`, `Tertiary 3–5km`, `Extended >5km`) with `unique_visitors`, `total_visits`, `average_distance_km`, `median_distance_km`, `visitor_percentage`, `visit_percentage`.
- **`visitor_origin_catchment.csv` (`143` rows):** Store $\times$ `origin_zone_id` spatial attribution.
- **`store_catchment_summary.csv` (`26` rows):** Store-level catchment profile (`Hyper-Local (Walkable)` `14`, `District-Level` `4`, `Regional Destination` `8`).
- **`store_catchment_geometries/store_catchment_geometries.csv` (`78` rows):** 36-vertex WGS84 polygon rings (`1.0`, `3.0`, `5.0` km radii) per store.
- **`catchment_overlap.csv` (`325` pairs):** `store_a_id < store_b_id`, `distance_between_stores_km`, `intersection_area_sq_km`, `store_a_overlap_percentage`, `store_b_overlap_percentage`, `intersection_over_union`, `overlap_category`.
- **`shared_visitor_analysis.csv` (`325` pairs):** `shared_visitors`, `shared_visitor_pct_a`, `shared_visitor_pct_b`, `avg_shared_visitor_pct`, `jaccard_similarity`.
- **`cannibalization_risk_scores.csv` (`325` pairs):** Component scores (`overlap_score`, `shared_visitor_score`, `proximity_score`, `jaccard_score`, `zone_score`), `category_multiplier`, `cannibalization_risk_score` (`0–100`), `risk_tier` (`High Risk`, `Medium Risk`, `Low Risk`), `relationship_type`.
- **`store_cannibalization_summary.csv` (`26` rows):** Peer counts per tier, `max_cannibalization_risk_score`, `highest_risk_peer_store_name`, `overall_store_vulnerability`.
