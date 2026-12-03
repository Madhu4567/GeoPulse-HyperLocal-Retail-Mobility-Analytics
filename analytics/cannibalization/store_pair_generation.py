"""
Store Pair Generation Module
============================
Generates unique, non-reflexive pairs of stores (A < B) with metadata,
spatial distance, commercial zone mapping, and category/brand comparability flags.
"""

from pathlib import Path
from itertools import combinations
import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_PROCESSED_DIR = BASE_DIR / "data" / "processed"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculates great-circle distance in kilometers using the Haversine formula."""
    r = 6371.0088
    phi1, phi2 = radians(lat1), radians(lat2)
    delta_phi = radians(lat2 - lat1)
    delta_lambda = radians(lon2 - lon1)
    a = sin(delta_phi / 2.0) ** 2 + cos(phi1) * cos(phi2) * sin(delta_lambda / 2.0) ** 2
    c = 2.0 * asin(sqrt(min(1.0, max(0.0, a))))
    return round(r * c, 3)


e-Category Pairs: {same_cat_count} | Same-Brand Pairs: {same_brand_count}")
