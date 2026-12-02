# GeoPulse – Catchment Analysis Guide

## Store Catchment Delineation & Visitor Origin Profiling

**Module:** `analytics/catchment_analysis/`  
**Outputs Generated:**
1. `data/processed/distance_based_catchment.csv`
2. `data/processed/visitor_origin_catchment.csv`
3. `data/processed/store_catchment_summary.csv`
4. `data/processed/store_catchment_geometries/store_catchment_geometries.csv`
5. `data/processed/store_catchment_geometries/store_catchment_geometries.geojson`
6. `data/processed/catchment_overlap.csv`

---

## 1. Overview
Catchment analysis identifies where a store's customers originate, how far they travel, what geographic zones supply footfall, and where store market areas intersect.

### Catchment Distance Rings:
- **Primary Band (0–1 km):** Walkable sphere, 5–15 minute walk.
- **Secondary Band (1–3 km):** District sphere, transit/cycle trip.
- **Tertiary Band (3–5 km):** Outer district sphere, subway/car.
- **Extended Band (>5 km):** Regional attraction sphere.

---

## 2. Catchment Profile Classification
Every active store is classified into one of three behavioral profiles:
- **Hyper-Local (Walkable):** Stores where $\ge 50\%$ of unique visitors originate within 1.0 km. Examples include convenience stores (*7-Express*, *QuickStop*) and neighborhood pharmacies (*CarePlus*).
- **District-Level:** Stores capturing most visitors within 1–3 km. Examples include supermarkets (*WholeGreens*) and local electronics shops.
- **Regional Destination:** Stores drawing $\ge 40\%$ of patrons from beyond 3 km. Examples include fashion flagship boutiques (*UrbanThread*) and major department stores (*Barneys Corner*, *Macy Plaza*).

---

## 3. Geometric Buffer Specifications
- Geodesic circle buffers are projected on the WGS84 ellipsoid using spherical trigonometry at 36 points per polygon ring.
- Standard radii evaluated: **1.0 km, 3.0 km, and 5.0 km**.
- Exported in both WKT CSV format for database ingestion and GeoJSON FeatureCollection format for direct rendering in Kepler.gl and Mapbox.
