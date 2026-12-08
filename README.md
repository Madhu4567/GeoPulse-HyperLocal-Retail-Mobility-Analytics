
# GeoPulse — Hyper-Local Retail Mobility Analytics

**Domain:** Retail Strategy & Geospatial Analytics

GeoPulse is a learning prototype that uses synthetic, anonymized-style GPS pings to explore hourly footfall, store catchment areas, spatial overlap, and potential traffic cannibalization.

> **Privacy and accuracy:** Use synthetic data only at this stage. Do not upload real mobile-location data or personally identifiable information. Any cannibalization percentage must be calculated from the generated dataset and labelled as an estimate, not a real-world fact.

## Future Technology Integrations (Planned)
- Python / PySpark — data generation and processing
- Snowflake — storage and `GEOGRAPHY` operations (when configured)
- Apache Sedona — spatial joins (when configured)
- dbt — hourly footfall transformations
- Kepler.gl — geospatial visualization
- Apache Airflow — orchestration

## Repository structure
text
data/                 # Synthetic raw and processed datasets
notebooks/            # Exploration
src/data_generation/  # Synthetic GPS ping generation
src/data_quality/     # Schema and quality checks
src/spatial_processing/ # Spatial joins
src/analytics/        # Footfall and overlap metrics
sql/snowflake/        # Snowflake SQL
dbt/                  # dbt models
dashboard/            # Kepler.gl/dashboard assets
airflow/dags/         # Airflow DAGs
tests/                # Tests
reports/              # Findings and charts
docs/                 # Architecture and scope


## Milestones
1. Define schema and generate synthetic GPS pings.
2. Validate coordinates and timestamps.
3. Design Snowflake tables and load data if account access is available.
4. Implement point-in-polygon spatial joins.
5. Aggregate hourly footfall with dbt.
6. Estimate catchment overlap.
7. Visualize results with Kepler.gl.
8. Add orchestration and tests.
9. ## Project Implementation – Work Completed

The GeoPulse project is developed in multiple phases, covering synthetic data generation, spatial processing, analytics, data quality validation, and dashboard development.

### Week 1 – Data Generation and Core Analytics

**1. Project Setup**
- Created the project repository and structured the development folders.
- Organized source code, datasets, analytics modules, tests, and dashboard files.

**2. Synthetic Data Generation**
- Generated synthetic GPS ping data for 100 devices.
- Generated location details for 20 retail stores.
- Created 5,000 GPS records containing device IDs, latitude, longitude, and timestamps.
- Used synthetic data to avoid real customer location and personal information.

**3. Spatial Processing**
- Implemented the Haversine distance formula to calculate geographical distances.
- Identified the nearest store for each GPS ping.
- Generated processed GPS records with nearest-store IDs and calculated distances.

**4. Store-Level Analytics**
- Calculated GPS ping counts and unique device associations for each store.
- Developed hourly GPS activity analysis.
- Identified store peak activity hours and store performance rankings.

**5. Store Catchment Analysis**
- Calculated average, minimum, maximum, and median distances.
- Categorized GPS-to-store distances into 0–1 km, 1–3 km, 3–5 km, and above 5 km bands.

### Week 2 – Advanced Analytics and Visualization

**1. Store Proximity and Overlap Analysis**
- Calculated geographical distances between store pairs.
- Analyzed proximity thresholds of 1 km, 2 km, and 3 km.
- Evaluated 190 possible store pairs.

**2. Device Mobility Analysis**
- Identified devices associated with multiple stores.
- Calculated shared device counts between store pairs.
- Implemented Jaccard similarity to measure mobility overlap.

**3. Consolidated Store Insights**
- Combined store activity, performance, catchment, and mobility metrics.
- Generated a consolidated store-level analytics dataset.

**4. Potential Cannibalization Analysis**
- Combined geographical proximity and device mobility overlap.
- Identified potential overlapping store pairs using defined distance and similarity thresholds.

**5. Store Risk Classification**
- Classified store pairs into High, Medium, and Low risk categories.
- Generated risk summaries with counts and percentages.

**6. Data Quality and Testing**
- Implemented data validation checks for missing values, duplicate records, coordinate validity, timestamps, and data types.
- Created automated unit tests.
- Validated the project with 8 passing tests.

**7. Streamlit Dashboard**
- Developed an interactive dashboard using Python and Streamlit.
- Added store-level analytics, catchment metrics, mobility insights, and data quality information.
- Enabled users to explore the generated analytical results.

**8. Power BI Dashboard**
- Started developing an executive reporting dashboard using Power BI.
- Created KPI cards for total stores, GPS pings, distinct devices, average distance, and potential overlap pairs.
- Added store risk distribution and store performance visuals.
- Additional visuals and formatting are in progress.

### Project Results and Key Metrics

| Metric | Result |
|---|---:|
| Total Stores | 20 |
| Synthetic GPS Records | 5,000 |
| Distinct Devices | 100 |
| Store Pairs Analyzed | 190 |
| Devices Observed Across Multiple Stores | 29 |
| Potential Overlap Pairs | 2 |
| High-Risk Store Pairs | 1 |
| Medium-Risk Store Pairs | 2 |
| Low-Risk Store Pairs | 187 |
| Automated Tests Passed | 8 |

### Implemented Technology Stack

- **Programming Language:** Python
- **Data Processing:** Pandas, NumPy
- **Spatial Distance Calculation:** Haversine Formula
- **Data Visualization:** Streamlit, Power BI
- **Testing:** Pytest
- **Version Control:** Git and GitHub

### Project Limitations and Future Enhancements

- The current implementation uses synthetic GPS data.
- Nearest-store mapping represents geographical proximity, not confirmed physical store visits.
- GPS ping counts should not be interpreted as actual customer footfall or sales.
- Potential cannibalization results are analytical estimates, not confirmed business outcomes.
- Future enhancements may include Snowflake integration, Apache Sedona, dbt transformations, Kepler.gl geospatial visualization, and Apache Airflow orchestration.

### Current Project Status

Core data generation, spatial processing, analytics modules, data quality validation, and Streamlit dashboard development have been completed.

Power BI executive dashboard development is currently in progress. Further enhancements and integrations are planned.

## Quick start
Python 3.10+ recommended.
bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

This is scaffolding only. Do not claim cloud/tool integrations until they are configured and tested.

