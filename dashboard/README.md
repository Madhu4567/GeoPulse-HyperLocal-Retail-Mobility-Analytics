# GeoPulse Dashboard

Interactive geospatial retail mobility analytics application built with **Streamlit**, **Kepler.gl**, and **Plotly**.

## Architecture
- `app.py`: Application entry point, sidebar filters, header, and 5-section router.
- `data/`: Validated, privacy-safe, TTL-cached data loaders (`data_loader.py`, `data_validator.py`, `data_cache.py`).
- `components/`: Global filters (`filters.py`), KPI cards (`kpi_cards.py`), Plotly charts (`charts.py`), 7 Kepler.gl layer builders (`map_layers.py`), and navigation (`navigation.py`).
- `maps/`: Kepler.gl v1 styling, tooltip definitions, and standalone HTML generator (`layer_config.py`, `kepler_config.py`, `map_generator.py`).
- `pages/`: Dedicated views for Executive Overview, Footfall Analytics, Geographic Analysis, Catchment Analysis, and Cannibalization Analysis.

## Running Locally
```powershell
& 'c:\Users\yash\geoplus\.venv\Scripts\streamlit.exe' run dashboard/app.py
```
