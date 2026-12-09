# GeoPulse — Final Project Presentation (Slide Deck Outline)

> **Slide Deck File:** `reports/GeoPulse_Final_Presentation.pptx` (12 Slides)  
> **Project:** GeoPulse — Hyper-Local Retail Mobility Analytics  

---

## Slide 1: GeoPulse – Hyper-Local Retail Mobility Analytics
- **Subtitle:** Geospatial Intelligence for Smarter Retail Location Decisions
- **Scope:** End-to-End Data Engineering, Spatial Processing, dbt Analytics, Catchment & Cannibalization Modeling, Kepler.gl Dashboard, and Apache Airflow Orchestration.

## Slide 2: Problem Statement
- Retailers lack granular visibility into customer origin, true footfall, and trade area overlap.
- Raw GPS pings confuse passing foot traffic with real store visits.
- Unchecked urban expansion risks internal brand cannibalization and wasted capital.

## Slide 3: Objectives & Proposed Solution
- Convert raw anonymized GPS pings into verified dwell-based store visits.
- Attribute stores & visits to Manhattan commercial zones without double-counting.
- Quantify store catchments, circular lens overlap, and multi-factor cannibalization risk.
- Deliver insights through an interactive 7-layer Kepler.gl + Plotly dashboard orchestrated by Apache Airflow.

## Slide 4: System Architecture (8-Layer Platform)
- Data Sources $\rightarrow$ Cleaning & Quality $\rightarrow$ Spatial Processing (Haversine/Sedona) $\rightarrow$ Commercial Zoning $\rightarrow$ Snowflake/dbt $\rightarrow$ Catchment & Cannibalization $\rightarrow$ Kepler.gl Dashboard $\leftarrow$ Airflow DAG.

## Slide 5: Technology Stack
- **Processing & Spatial:** Python 3.12, Pandas 3.1, NumPy 2.5, Shapely 2.2, GeoPandas 1.2, Haversine, Apache Sedona.
- **Warehouse & Transform:** Snowflake (`GEOPULSE_DB`), dbt (14 SQL models + 4 assertions).
- **Orchestration & Viz:** Apache Airflow (`geopulse_pipeline`), Kepler.gl 0.4.0, Plotly 7.2.0, Streamlit 1.68.0.

## Slide 6: Data Engineering & Spatial Processing
- **25,152** raw GPS pings across **500** users $\rightarrow$ **22,991** cleaned records (`2,161` rejected, `8.59%`).
- Haversine nearest-store mapping (`0.135 km` mean distance) & Sedona spatial proximity joins (`17,872` pairs).
- Spatiotemporal visit clustering ($\le 50\text{m}$, $5–180\text{ min}$ dwell) $\rightarrow$ **3,487 confirmed visits** (`22.83 min` avg dwell).

## Slide 7: Footfall & Commercial Zoning Analytics
- **6** validated non-overlapping Manhattan zones (`0.98–1.34 km²` geodesic area).
- Top commercial zone: **Midtown / Herald Square (`ZN_001`)** with `684` visits (`698.81 visits/km²`).
- Top store: **Roast & Bean Midtown (`STR_021`)** with `169` visits and `143` unique patrons.
- White-space opportunity: **Chelsea / Meatpacking (`ZN_006`)** currently has `0` active stores.

## Slide 8: Catchment & Cannibalization Analysis
- **Store Catchments (`26` stores):** `14` Hyper-Local (53.8%), `4` District-Level (15.4%), `8` Regional Destination (30.8%).
- **325 Store Pairs:** `159` show $>50\%$ geographic overlap at 3 km, yet only **3 pairs (0.9%)** pose **High Cannibalization Risk ($\ge 60$)**:
  - `STR_021` vs `STR_028` (*Roast & Bean Midtown*, `71.02`)
  - `STR_017` vs `STR_025` (*Barneys Corner UES*, `61.63`)
  - `STR_003` vs `STR_013` (*7-Express vs QuickStop Union Sq*, `61.02`)

## Slide 9: Interactive Kepler.gl & Plotly Dashboard
- **5 Analytical Views:** Executive Overview, Footfall Analytics, Geographic Analysis, Catchment Analysis, Cannibalization Analysis.
- **7 Kepler.gl Layers:** Stores, Privacy-Safe GPS Heatmap, 3D Hexagons, Commercial Zones, Catchments (`1/3/5 km`), Shapely Overlap Lenses, Cannibalization Arcs.
- **7 Global Filters + 11 Plotly Charts:** Real-time cross-filtering across KPIs, visuals, and maps.

## Slide 10: Apache Airflow Pipeline & Integration
- **`geopulse_pipeline` DAG:** 11 sequential tasks from input validation through dashboard cache preparation.
- Built-in retries (`2`), structured failure logging, strict visit conservation gates (`3,487` in = `3,487` out), and native Windows runner (`run_local_pipeline.py`).

## Slide 11: Testing Results & Key Challenges
- **100% Automated Pass Rate:** All unit, integration, dbt, pipeline, and dashboard tests passing.
- **Challenges Solved:** Geodesic WGS84 math (avoiding degree distortion), SQLite `CAST(... AS DATE)` truncation fix in dbt local runner, Kepler.gl 0.4.0 HTML export compatibility, and privacy-safe GPS spatial binning.

## Slide 12: Conclusion & Future Scope
- GeoPulse successfully proves an end-to-end geospatial retail intelligence workflow from raw GPS telemetry to executive decision-making.
- **Future Scope:** Live POS revenue integration, automated expansion site scoring (`ZN_006`), and real-time streaming mobility pipelines.
