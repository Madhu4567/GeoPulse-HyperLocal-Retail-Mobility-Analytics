"""
GeoPulse Kepler.gl Configuration Builder
========================================
Constructs the complete Kepler.gl v1 configuration object specifying map viewport
(centered on Manhattan NYC), dark cartographic theme, tooltip schemas, and layers.
"""

import os
from typing import Dict, Any
from dashboard.maps.layer_config import TOOLTIP_FIELDS, build_layers_config


def build_kepler_config(
    center_lat: float = 40.7460,
    center_lon: float = -73.9840,
    zoom: float = 12.1,
    pitch: float = 25.0,
    visible_layers: Dict[str, bool] = None,
    hexagon_radius_km: float = 0.25,
) -> Dict[str, Any]:
    """Build complete Kepler.gl JSON configuration dictionary."""
    layers = build_layers_config(
        visible_layers=visible_layers,
        hexagon_radius_km=hexagon_radius_km,
    )
    default_style = "dark" if os.getenv("MAPBOX_API_KEY") else "dark-matter"

    return {
        "version": "v1",
        "config": {
            "visState": {
                "filters": [],
                "layers": layers,
                "interactionConfig": {
                    "tooltip": {
                        "fieldsToShow": TOOLTIP_FIELDS,
                        "compareMode": False,
                        "compareType": "absolute",
                        "enabled": True,
                    },
                    "brush": {"size": 0.5, "enabled": False},
                    "geocoder": {"enabled": False},
                    "coordinate": {"enabled": True},
                },
                "layerBlending": "normal",
                "splitMaps": [],
                "animationConfig": {"currentTime": None, "speed": 1},
            },
            "mapState": {
                "bearing": 0,
                "dragRotate": True,
                "latitude": center_lat,
                "longitude": center_lon,
                "pitch": pitch,
                "zoom": zoom,
                "isSplit": False,
            },
            "mapStyle": {
                "styleType": default_style,
                "topLayerGroups": {},
                "visibleLayerGroups": {
                    "label": True,
                    "road": True,
                    "border": False,
                    "building": True,
                    "water": True,
                    "land": True,
                    "3d building": False,
                },
                "mapStyles": {},
            },
        },
    }
