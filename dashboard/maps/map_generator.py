"""
GeoPulse Kepler.gl Map Generator
================================
Initializes interactive Kepler.gl map instances from prepared geospatial DataFrames,
auto-centers the viewport on active selections, and exports standalone HTML strings
for rendering inside Streamlit or saving as standalone interactive web maps.
"""

from typing import Dict, Any, Optional, Tuple
from pathlib import Path
import os
import tempfile
import pandas as pd

from dashboard.data.data_loader import DashboardDataBundle
from dashboard.components.map_layers import build_all_map_layers
from dashboard.maps.kepler_config import build_kepler_config


def compute_viewport_center(layers: Dict[str, pd.DataFrame]) -> Tuple[float, float, float]:
    """Compute optimal (lat, lon, zoom) centered around active retail stores or zones."""
    stores_df = layers.get("retail_stores", pd.DataFrame())
    if not stores_df.empty and "latitude" in stores_df.columns and "longitude" in stores_df.columns:
        lat = float(stores_df["latitude"].mean())
        lon = float(stores_df["longitude"].mean())
        lat_span = float(stores_df["latitude"].max() - stores_df["latitude"].min())
        if len(stores_df) == 1 or lat_span < 0.005:
            zoom = 13.5
        elif lat_span < 0.025:
            zoom = 12.8
        else:
            zoom = 12.1
        return lat, lon, zoom
    return 40.7460, -73.9840, 12.1


def prepare_map_inputs(
    bundle: DashboardDataBundle,
    visible_layers: Dict[str, bool] = None,
    hexagon_radius_km: float = 0.25,
    include_layer_keys: Optional[list] = None,
) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    """Build non-empty layer DataFrames and matching Kepler.gl config dictionary."""
    all_layers = build_all_map_layers(bundle)
    if include_layer_keys is not None:
        selected_layers = {k: v for k, v in all_layers.items() if k in include_layer_keys}
    else:
        selected_layers = all_layers

    non_empty_data = {name: df for name, df in selected_layers.items() if df is not None and not df.empty}
    lat, lon, zoom = compute_viewport_center(all_layers)
    config = build_kepler_config(
        center_lat=lat,
        center_lon=lon,
        zoom=zoom,
        visible_layers=visible_layers,
        hexagon_radius_km=hexagon_radius_km,
    )
    return non_empty_data, config


def create_kepler_map(
    bundle: DashboardDataBundle,
    visible_layers: Dict[str, bool] = None,
    hexagon_radius_km: float = 0.25,
    height: int = 640,
    include_layer_keys: Optional[list] = None,
) -> Tuple[Any, Dict[str, pd.DataFrame], Dict[str, Any]]:
    """Create a configured KeplerGl widget instance and return (map_obj, active_layers, config)."""
    non_empty_data, config = prepare_map_inputs(
        bundle=bundle,
        visible_layers=visible_layers,
        hexagon_radius_km=hexagon_radius_km,
        include_layer_keys=include_layer_keys,
    )
    from keplergl import KeplerGl

    kepler_map = KeplerGl(
        height=height,
        data=non_empty_data,
        config=config,
        mapbox_token=os.getenv("MAPBOX_API_KEY", ""),
        app_name="GeoPulse",
        theme="dark",
    )
    return kepler_map, non_empty_data, config


def render_kepler_html(
    bundle: DashboardDataBundle,
    visible_layers: Dict[str, bool] = None,
    hexagon_radius_km: float = 0.25,
    height: int = 640,
    include_layer_keys: Optional[list] = None,
) -> str:
    """Render Kepler.gl map to standalone interactive HTML string."""
    non_empty_data, config = prepare_map_inputs(
        bundle=bundle,
        visible_layers=visible_layers,
        hexagon_radius_km=hexagon_radius_km,
        include_layer_keys=include_layer_keys,
    )
    if not non_empty_data:
        return ""

    token = os.getenv("MAPBOX_API_KEY", "")

    # keplergl >= 0.4.0 exposes export_map_html directly without instantiating IPython comms
    try:
        from keplergl._html_export import export_map_html

        return export_map_html(
            data=non_empty_data,
            config=config,
            read_only=False,
            center_map=False,
            mapbox_token=token,
            app_name="GeoPulse",
            theme="dark",
        )
    except ImportError:
        kepler_map, _, _ = create_kepler_map(
            bundle=bundle,
            visible_layers=visible_layers,
            hexagon_radius_km=hexagon_radius_km,
            height=height,
            include_layer_keys=include_layer_keys,
        )
        if hasattr(kepler_map, "_repr_html_"):
            html_bytes = kepler_map._repr_html_(center_map=False)
            return html_bytes.decode("utf-8") if isinstance(html_bytes, bytes) else str(html_bytes)

        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as tmp:
            tmp_path = tmp.name
        try:
            kepler_map.save_to_html(file_name=tmp_path, center_map=False)
            return Path(tmp_path).read_text(encoding="utf-8")
        finally:
            Path(tmp_path).unlink(missing_ok=True)


def save_kepler_map_html(
    bundle: DashboardDataBundle,
    output_path: Path,
    visible_layers: Dict[str, bool] = None,
    hexagon_radius_km: float = 0.25,
) -> Path:
    """Save standalone interactive Kepler.gl map HTML file to disk."""
    html_str = render_kepler_html(
        bundle=bundle,
        visible_layers=visible_layers,
        hexagon_radius_km=hexagon_radius_km,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_str, encoding="utf-8")
    return output_path


def embed_kepler_html(html_str: str, height: int = 560) -> None:
    """Embed rendered Kepler.gl HTML cleanly across Streamlit versions."""
    import streamlit as st

    if hasattr(st, "iframe"):
        st.iframe(html_str, height=height, width="stretch")
    else:
        import streamlit.components.v1 as components

        components.html(html_str, height=height, scrolling=False)
