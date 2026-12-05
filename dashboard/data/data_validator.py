"""
GeoPulse Dashboard Data Validator
=================================
Validates dataset presence, non-emptiness, required columns, geographic coordinate
bounds (WGS84), and WKT polygon geometry syntax before dashboard rendering.
"""

from typing import Dict, List, Tuple, Any
import pandas as pd


class ValidationResult:
    """Structured validation outcome for a single dashboard dataset."""

    def __init__(
        self,
        dataset_name: str,
        is_valid: bool,
        row_count: int = 0,
        missing_columns: List[str] = None,
        invalid_coordinates: int = 0,
        invalid_geometries: int = 0,
        message: str = "",
    ):
        self.dataset_name = dataset_name
        self.is_valid = is_valid
        self.row_count = row_count
        self.missing_columns = missing_columns or []
        self.invalid_coordinates = invalid_coordinates
        self.invalid_geometries = invalid_geometries
        self.message = message

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dataset_name": self.dataset_name,
            "is_valid": self.is_valid,
            "row_count": self.row_count,
            "missing_columns": self.missing_columns,
            "invalid_coordinates": self.invalid_coordinates,
            "invalid_geometries": self.invalid_geometries,
            "message": self.message,
        }


def validate_required_columns(df: pd.DataFrame, required_columns: List[str]) -> List[str]:
    """Return list of required columns missing from DataFrame."""
    return [col for col in required_columns if col not in df.columns]


def validate_coordinates(
    df: pd.DataFrame,
    lat_col: str = "latitude",
    lon_col: str = "longitude",
) -> Tuple[pd.DataFrame, int]:
    """Filter out invalid or out-of-bounds WGS84 coordinates and return count removed."""
    if lat_col not in df.columns or lon_col not in df.columns:
        return df, 0

    lat_valid = pd.to_numeric(df[lat_col], errors="coerce").between(-90.0, 90.0)
    lon_valid = pd.to_numeric(df[lon_col], errors="coerce").between(-180.0, 180.0)
    mask = lat_valid & lon_valid
    invalid_count = int((~mask).sum())
    if invalid_count > 0:
        return df[mask].copy(), invalid_count
    return df, 0


def validate_wkt_geometries(df: pd.DataFrame, geom_col: str = "geometry") -> Tuple[pd.DataFrame, int]:
    """Verify non-empty WKT polygon/multipolygon strings; filter malformed geometries."""
    if geom_col not in df.columns:
        return df, 0

    def _is_valid_wkt(val: Any) -> bool:
        if not isinstance(val, str):
            return False
        s = val.strip().upper()
        return (s.startswith("POLYGON") or s.startswith("MULTIPOLYGON")) and "(" in s and ")" in s

    mask = df[geom_col].apply(_is_valid_wkt)
    invalid_count = int((~mask).sum())
    if invalid_count > 0:
        return df[mask].copy(), invalid_count
    return df, 0


def validate_dataset(
    df: pd.DataFrame,
    dataset_name: str,
    required_columns: List[str],
    lat_col: str = None,
    lon_col: str = None,
    geom_col: str = None,
) -> Tuple[pd.DataFrame, ValidationResult]:
    """Validate a DataFrame against schema, coordinate bounds, and WKT geometries."""
    if df is None:
        return pd.DataFrame(), ValidationResult(
            dataset_name=dataset_name,
            is_valid=False,
            message=f"Dataset '{dataset_name}' file is missing or unreadable.",
        )

    if df.empty:
        return df, ValidationResult(
            dataset_name=dataset_name,
            is_valid=False,
            row_count=0,
            message=f"Dataset '{dataset_name}' exists but contains 0 rows.",
        )

    missing_cols = validate_required_columns(df, required_columns)
    if missing_cols:
        return df, ValidationResult(
            dataset_name=dataset_name,
            is_valid=False,
            row_count=len(df),
            missing_columns=missing_cols,
            message=f"Dataset '{dataset_name}' missing required columns: {missing_cols}",
        )

    invalid_coords = 0
    if lat_col and lon_col:
        df, invalid_coords = validate_coordinates(df, lat_col=lat_col, lon_col=lon_col)

    invalid_geoms = 0
    if geom_col:
        df, invalid_geoms = validate_wkt_geometries(df, geom_col=geom_col)

    is_valid = not df.empty
    msg = "Validated successfully."
    if not is_valid:
        msg = f"All rows in '{dataset_name}' failed coordinate or geometry validation."

    return df, ValidationResult(
        dataset_name=dataset_name,
        is_valid=is_valid,
        row_count=len(df),
        missing_columns=[],
        invalid_coordinates=invalid_coords,
        invalid_geometries=invalid_geoms,
        message=msg,
    )
