"""
GeoPulse Kepler.gl Layer Definitions & Styling Config
=====================================================
Defines clean visual encoding, color palettes, tooltip fields, and layer toggles
for all 7 GeoPulse geospatial layers.
"""

from typing import Dict, Any, List


TOOLTIP_FIELDS: Dict[str, List[Dict[str, Any]]] = {
    "retail_stores": [
        {"name": "store_name", "format": None},
        {"name": "store_id", "format": None},
        {"name": "store_category", "format": None},
        {"name": "zone_name", "format": None},
        {"name": "total_visits", "format": None},
        {"name": "unique_visitors", "format": None},
    ],
    "gps_mobility_heatmap": [
        {"name": "observation_count", "format": None},
        {"name": "data_source", "format": None},
    ],
    "footfall_hexagons": [
        {"name": "visit_count", "format": None},
        {"name": "unique_visitors", "format": None},
    ],
    "commercial_zones": [
        {"name": "zone_name", "format": None},
        {"name": "zone_id", "format": None},
        {"name": "zone_type", "format": None},
        {"name": "store_count", "format": None},
        {"name": "total_visits", "format": None},
        {"name": "unique_visitors", "format": None},
    ],
    "store_catchments": [
        {"name": "store_id", "format": None},
        {"name": "store_name", "format": None},
        {"name": "catchment_category", "format": None},
        {"name": "area_sq_km", "format": None},
        {"name": "unique_visitors", "format": None},
        {"name": "total_visits", "format": None},
    ],
    "catchment_overlap": [
        {"name": "store_a_name", "format": None},
        {"name": "store_b_name", "format": None},
        {"name": "intersection_area_sq_km", "format": None},
        {"name": "store_a_overlap_percentage", "format": None},
        {"name": "store_b_overlap_percentage", "format": None},
        {"name": "intersection_over_union", "format": None},
    ],
    "cannibalization_risk": [
        {"name": "store_a_name", "format": None},
        {"name": "store_b_name", "format": None},
        {"name": "distance_km", "format": None},
        {"name": "catchment_overlap_pct", "format": None},
        {"name": "shared_visitors", "format": None},
        {"name": "jaccard_similarity", "format": None},
        {"name": "cannibalization_risk_score", "format": None},
        {"name": "risk_tier", "format": None},
    ],
}


def build_layers_config(
    visible_layers: Dict[str, bool] = None,
    hexagon_radius_km: float = 0.25,
) -> List[Dict[str, Any]]:
    """Build Kepler.gl visState.layers definitions for all 7 layers."""
    vis = visible_layers or {
        "retail_stores": True,
        "gps_mobility_heatmap": False,
        "footfall_hexagons": False,
        "commercial_zones": True,
        "store_catchments": False,
        "catchment_overlap": False,
        "cannibalization_risk": True,
    }

    return [
        # Layer 1: Retail Store Locations (Point)
        {
            "id": "layer_retail_stores",
            "type": "point",
            "config": {
                "dataId": "retail_stores",
                "label": "Retail Store Locations",
                "color": [34, 211, 238],
                "columns": {"lat": "latitude", "lng": "longitude"},
                "isVisible": vis.get("retail_stores", True),
                "visConfig": {
                    "radius": 18,
                    "fixedRadius": False,
                    "opacity": 0.92,
                    "outline": True,
                    "thickness": 2,
                    "strokeColor": [255, 255, 255],
                    "colorRange": {
                        "name": "Uber Viz Qualitative 1.2",
                        "type": "qualitative",
                        "category": "Uber",
                        "colors": ["#12939A", "#DDB27C", "#88572C", "#FF991F", "#F15C17", "#223F9A", "#DA70BF"],
                    },
                    "radiusRange": [10, 28],
                    "filled": True,
                },
                "textLabel": [
                    {
                        "field": {"name": "store_id", "type": "string"},
                        "color": [248, 250, 252],
                        "size": 11,
                        "offset": [0, 14],
                        "anchor": "top",
                    }
                ],
            },
            "visualChannels": {
                "colorField": {"name": "store_category", "type": "string"},
                "colorScale": "ordinal",
                "sizeField": {"name": "total_visits", "type": "integer"},
                "sizeScale": "sqrt",
            },
        },
        # Layer 2: GPS Mobility Heatmap
        {
            "id": "layer_gps_heatmap",
            "type": "heatmap",
            "config": {
                "dataId": "gps_mobility_heatmap",
                "label": "GPS Mobility Density (Aggregated Pings)",
                "columns": {"lat": "latitude", "lng": "longitude"},
                "isVisible": vis.get("gps_mobility_heatmap", False),
                "visConfig": {
                    "opacity": 0.8,
                    "colorRange": {
                        "name": "Global Warming",
                        "type": "sequential",
                        "category": "Uber",
                        "colors": ["#5A1846", "#900C3F", "#C70039", "#E3611C", "#F1920E", "#FFC300"],
                    },
                    "radius": 28,
                },
            },
            "visualChannels": {
                "weightField": {"name": "observation_count", "type": "integer"},
                "weightScale": "linear",
            },
        },
        # Layer 3: Hexagon Aggregation
        {
            "id": "layer_footfall_hexagons",
            "type": "hexagon",
            "config": {
                "dataId": "footfall_hexagons",
                "label": "Footfall Hexagon Aggregation (Confirmed Visits)",
                "columns": {"lat": "latitude", "lng": "longitude"},
                "isVisible": vis.get("footfall_hexagons", False),
                "visConfig": {
                    "opacity": 0.78,
                    "worldUnitSize": hexagon_radius_km,
                    "resolution": 8,
                    "colorRange": {
                        "name": "Uber Viz Sequential 4",
                        "type": "sequential",
                        "category": "Uber",
                        "colors": ["#E6FAFA", "#AAD7D9", "#6CB4B8", "#2B8B92", "#125C68", "#073440"],
                    },
                    "coverage": 0.88,
                    "sizeRange": [0, 450],
                    "percentile": [0, 100],
                    "elevationPercentile": [0, 100],
                    "elevationScale": 5,
                    "enableElevationZoomFactor": True,
                    "colorAggregation": "sum",
                    "sizeAggregation": "sum",
                    "enable3d": True,
                },
            },
            "visualChannels": {
                "colorField": {"name": "visit_count", "type": "integer"},
                "colorScale": "quantile",
                "sizeField": {"name": "visit_count", "type": "integer"},
                "sizeScale": "linear",
            },
        },
        # Layer 4: Commercial Zone Polygons
        {
            "id": "layer_commercial_zones",
            "type": "geojson",
            "config": {
                "dataId": "commercial_zones",
                "label": "Commercial Zones",
                "columns": {"geojson": "geometry"},
                "isVisible": vis.get("commercial_zones", True),
                "visConfig": {
                    "opacity": 0.25,
                    "strokeOpacity": 0.9,
                    "thickness": 2.5,
                    "strokeColor": [56, 189, 248],
                    "colorRange": {
                        "name": "Uber Viz Sequential 2",
                        "type": "sequential",
                        "category": "Uber",
                        "colors": ["#1E293B", "#0EA5E9", "#38BDF8", "#7DD3FC"],
                    },
                    "filled": True,
                    "stroked": True,
                },
            },
            "visualChannels": {
                "colorField": {"name": "total_visits", "type": "integer"},
                "colorScale": "quantile",
            },
        },
        # Layer 5: Store Catchment Areas
        {
            "id": "layer_store_catchments",
            "type": "geojson",
            "config": {
                "dataId": "store_catchments",
                "label": "Store Catchment Polygons (1km / 3km / 5km)",
                "columns": {"geojson": "geometry"},
                "isVisible": vis.get("store_catchments", False),
                "visConfig": {
                    "opacity": 0.14,
                    "strokeOpacity": 0.75,
                    "thickness": 1.5,
                    "strokeColor": [168, 85, 247],
                    "colorRange": {
                        "name": "Catchment Tiers",
                        "type": "qualitative",
                        "category": "Custom",
                        "colors": ["#10B981", "#F59E0B", "#6366F1"],
                    },
                    "filled": True,
                    "stroked": True,
                },
            },
            "visualChannels": {
                "colorField": {"name": "catchment_tier", "type": "string"},
                "colorScale": "ordinal",
            },
        },
        # Layer 6: Catchment Overlap Regions
        {
            "id": "layer_catchment_overlap",
            "type": "geojson",
            "config": {
                "dataId": "catchment_overlap",
                "label": "Catchment Overlap Lenses (3km Intersection)",
                "columns": {"geojson": "geometry"},
                "isVisible": vis.get("catchment_overlap", False),
                "visConfig": {
                    "opacity": 0.30,
                    "strokeOpacity": 0.85,
                    "thickness": 1.5,
                    "strokeColor": [244, 63, 94],
                    "colorRange": {
                        "name": "Overlap Intensity",
                        "type": "sequential",
                        "category": "Custom",
                        "colors": ["#FDE68A", "#F59E0B", "#EA580C", "#DC2626"],
                    },
                    "filled": True,
                    "stroked": True,
                },
            },
            "visualChannels": {
                "colorField": {"name": "intersection_over_union", "type": "real"},
                "colorScale": "quantile",
            },
        },
        # Layer 7: Cannibalization Risk Links
        {
            "id": "layer_cannibalization_risk",
            "type": "arc",
            "config": {
                "dataId": "cannibalization_risk",
                "label": "Cannibalization Risk Links (Mobility-Based)",
                "columns": {
                    "lat0": "store_a_lat",
                    "lng0": "store_a_lon",
                    "lat1": "store_b_lat",
                    "lng1": "store_b_lon",
                },
                "isVisible": vis.get("cannibalization_risk", True),
                "visConfig": {
                    "opacity": 0.85,
                    "thickness": 3.5,
                    "colorRange": {
                        "name": "Risk Tiers",
                        "type": "qualitative",
                        "category": "Custom",
                        "colors": ["#EF4444", "#F59E0B", "#22C55E"],
                    },
                    "sizeRange": [1.5, 8.0],
                    "targetColor": [248, 113, 113],
                },
            },
            "visualChannels": {
                "colorField": {"name": "cannibalization_risk_score", "type": "real"},
                "colorScale": "quantile",
                "sizeField": {"name": "cannibalization_risk_score", "type": "real"},
                "sizeScale": "linear",
            },
        },
    ]
