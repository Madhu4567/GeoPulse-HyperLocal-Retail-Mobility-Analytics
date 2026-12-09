# GeoPulse — Live Demonstration Guide

> **Document:** Step-by-Step Presentation & Live Demo Script  
> **Project:** GeoPulse — Hyper-Local Retail Mobility Analytics  
> **Last Updated:** December 9, 2026  

---

## 1. Pre-Demo Environment Setup

1. Open PowerShell in `c:\Users\yash\geoplus`.
2. (Optional) Execute the end-to-end local pipeline to regenerate and validate all datasets fresh (~10–25 seconds):
   ```powershell
   & 'c:\Users\yash\geoplus\.venv\Scripts\python.exe' airflow/run_local_pipeline.py
   ```
3. Verify the test suite passes 100%:
   ```powershell
   & 'c:\Users\yash\geoplus\.venv\Scripts\python.exe' -m unittest discover -s tests -v
   ```
4. Launch the interactive GeoPulse Dashboard:
   ```powershell
   & 'c:\Users\yash\geoplus\.venv\Scripts\streamlit.exe' run dashboard/app.py
   ```
   Open `http://localhost:8501` in a browser with internet access (for Kepler.gl MapLibre CDN tiles).

---

## 2. Exact Demonstration Walkthrough Sequence

### Step 1: Start on **Executive Overview**
- Point out the header branding, Manhattan WGS84 study area, and **Last Data Refresh** timestamp.
- Walk through the **6 Portfolio KPI Cards**:
  - `26` Active Stores (out of 30 total; 4 inactive excluded from operational ranking)
  - `3,487` Confirmed Visits (requiring $\le 50\text{m}$ proximity + $\ge 5\text{ min}$ dwell — NOT raw GPS pings)
  - `500` Unique Visitors
  - `6` Commercial Zones
  - `22.83 min` Average Dwell Time
  - `3` High-Risk Store Pairs (Score $\ge 60.0$)
- Highlight the **Top Stores vs. Unique Visitors** and **Commercial Zone Footfall** charts (`ZN_001 Midtown` leads with 684 visits).

### Step 2: Demonstrate **Footfall Analytics**
- Select **Footfall Analytics** in the left sidebar.
- Show the **Hourly Footfall Distribution** peak-hour callout, **Daily Footfall Trend** (`2026-11-01`–`2026-11-07`), and **Weekday vs. Weekend** daily average chart.
- Show the **Store Peak-Hour & Dwell Summary** table (`STR_021 Roast & Bean - Midtown` ranks #1 with 169 visits and 143 unique patrons).

### Step 3: Explore **Geographic Analysis (Kepler.gl 7 Layers)**
- Select **Geographic Analysis**.
- Toggle layers live to show the analytical hierarchy:
  1. Enable **1. Retail Store Locations** + **4. Commercial Zone Polygons** (`ZN_006 Chelsea` visibly has 0 stores — whitespace expansion candidate).
  2. Enable **2. GPS Mobility Heatmap** (`6,603` anonymous ~11m bins; point out privacy note excluding `user_id`).
  3. Toggle **3. Hexagon Aggregation** and drag the **Hexagon Radius (km)** slider (`0.25` $\rightarrow$ `0.50 km`) to show 3D visit elevation bins.
  4. Enable **5. Store Catchment Polygons** and **6. Catchment Overlap Lenses** to reveal geodesic rings and Shapely intersection areas.
  5. Click **Export Interactive Kepler.gl Map (.html)** to demonstrate portable standalone map sharing.

### Step 4: Explain **Catchment Analysis**
- Select **Catchment Analysis**.
- Explain the behavioral segmentation: **14 Hyper-Local (Walkable)**, **4 District-Level**, and **8 Regional Destination** stores.
- Inspect the **Catchment Visits by Distance Band** and **Visitor Origin Zone** charts, plus the Kepler.gl Catchment & Overlap Lens map.

### Step 5: Explain **Cannibalization Analysis**
- Select **Cannibalization Analysis**.
- Emphasize the analytical guardrail: *"Mobility-based potential cannibalization risk (not proven sales loss)."*
- Show that out of `325` store pairs (`159` with $>50\%$ 3 km buffer overlap), **only 3 pairs** score **High Risk ($\ge 60$)**:
  1. `STR_021` vs `STR_028` (*Roast & Bean - Midtown*, 287m apart, Score **71.02** — Internal Brand Cannibalization)
  2. `STR_017` vs `STR_025` (*Barneys Corner - UES*, 286m apart, Score **61.63** — Internal Brand Cannibalization)
  3. `STR_003` vs `STR_013` (*7-Express* vs *QuickStop - Union Square*, 181m apart, Score **61.02** — Direct Category Competition)
- Expand the scoring methodology formula (`Overlap 30%`, `Shared Visitors 30%`, `Proximity 15%`, `Jaccard 15%`, `Zone 10%` $\times$ Category/Brand Multiplier).

### Step 6: Demonstrate **Global Interactive Filters**
- Filter **Geographic Region** to `Midtown`, or select a single store (`STR_021`) in **Store**, or filter **Date Range** to `2026-11-01` – `2026-11-03`.
- Observe KPIs, Plotly charts, tables, and Kepler.gl maps update simultaneously.

### Step 7: Explain **End-to-End Airflow Pipeline**
- Show `airflow/dags/geopulse_pipeline.py` (11-stage DAG) and `data/quality/pipeline_execution_report.json`.

---

## 3. Known Demo Limitations
- All data is synthetic (Manhattan NYC, Nov 1–7, 2026); results demonstrate methodology rather than live retail POS revenue.
- Snowflake cloud warehouse loading is verified via SQL DDL/loaders locally (`BLOCKED` only by absence of live account credentials).
- Native Airflow daemon requires Docker/WSL2 on Windows (`airflow/docker-compose.yml`); local execution runs via `airflow/run_local_pipeline.py`.
