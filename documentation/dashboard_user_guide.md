# GeoPulse – Dashboard User Guide

**Document:** End-User & Analyst Operating Guide  
**Project:** GeoPulse – Hyper-Local Retail Mobility Analytics  
**Version:** 1.0 (Phase 5)  

---

## 1. Launching the Dashboard

From the project root (`c:\Users\yash\geoplus`), launch the Streamlit application using the project virtual environment:

```powershell
& 'c:\Users\yash\geoplus\.venv\Scripts\streamlit.exe' run dashboard/app.py
```

The application opens locally in your default browser (typically `http://localhost:8501`).

---

## 2. Navigation & Dashboard Sections

Use the left sidebar **Navigation** menu to switch between the five core analytical views:

1. **Executive Overview:** Portfolio KPI cards (Active Stores, Total Visits, Unique Visitors, Commercial Zones, Avg Dwell Time, High-Risk Store Pairs), top store & zone bar charts, an interactive Kepler.gl overview map, and ranking tables.
2. **Footfall Analytics:** Diurnal hourly footfall curve with peak-hour callout, daily trend (`2026-11-01` to `2026-11-07`), store-level comparison, normalized weekday vs. weekend comparison, and store peak-hour summary table.
3. **Geographic Analysis:** Full-screen Kepler.gl explorer with interactive visibility toggles for all 7 layers, an adjustable **Hexagon Radius (km)** slider (`0.10–1.00 km`), privacy-safe GPS heatmap vs. confirmed visit layers, and an **Export Interactive Kepler.gl Map (.html)** download button.
4. **Catchment Analysis:** Travel distance band segmentation (`0–1`, `1–3`, `3–5`, `>5 km`), store catchment profile classifications (*Hyper-Local*, *District-Level*, *Regional Destination*), visitor-origin zone breakdown, and Kepler.gl catchment & overlap lens map.
5. **Cannibalization Analysis:** Mobility-based risk tier breakdown (*High*, *Medium*, *Low Risk*), Overlap vs. Shared Visitor scatter plot, weighted factor decomposition (Overlap 30%, Shared Visitors 30%, Proximity 15%, Jaccard 15%, Commercial Zone 10%), interactive arc risk map, and store vulnerability scorecards.

---

## 3. Global Sidebar Filters

All seven global filters update KPI cards, charts, summary tables, and Kepler.gl layers simultaneously:
1. **Date Range:** Filter mobility and visit metrics across calendar days (`2026-11-01` – `2026-11-07`).
2. **Geographic Region:** Focus on Manhattan sub-markets (*Midtown*, *Union Square / Flatiron*, *Upper East Side*, *SoHo*, *Financial District*, *Chelsea / Meatpacking*).
3. **Commercial Zone:** Isolate individual zones (`ZN_001`–`ZN_006`) or stores outside commercial zones (`UNZONED`).
4. **Store Category:** Filter by retail vertical (*Cafe & Bakery*, *Convenience*, *Department Store*, *Electronics*, *Fashion*, *Grocery*, *Pharmacy*).
5. **Store:** Inspect a single store (automatically displaying all 25 of its peer overlap/cannibalization relationships) or compare a custom subset of stores.
6. **Catchment Category & Buffer Rings:** Filter by behavioral catchment profile and toggle 1 km / 3 km / 5 km geodesic polygon rings.
7. **Cannibalization Risk Tier:** Focus exclusively on *High Risk* ($\ge 60$), *Medium Risk* ($30–59.9$), or *Low Risk* ($< 30$) pairs.

---

## 4. Analytical Interpretation Guidelines

- **GPS Observations vs. Confirmed Visits:** Raw GPS density layers reflect anonymized pedestrian/device presence across Manhattan, whereas Confirmed Visits require $\le 50\text{m}$ store proximity and $\ge 5\text{ minutes}$ dwell time.
- **Cannibalization Risk Scores:** Risk scores measure *potential* customer overlap and competitive friction inferred from mobility patterns — they do not represent verified financial revenue loss.
