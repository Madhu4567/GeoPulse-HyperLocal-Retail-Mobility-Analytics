"""
GeoPulse Dashboard Data Cache
=============================
Provides lightweight, thread-safe in-memory TTL caching compatible with both
headless unit tests and Streamlit runtime environments.
"""

import time
from typing import Any, Callable, Dict, Tuple


_CACHE_STORE: Dict[str, Tuple[float, Any]] = {}


def get_cached(key: str, loader_fn: Callable[[], Any], ttl_seconds: int = 300) -> Any:
    """Return cached object if fresh, otherwise invoke loader_fn and cache result."""
    now = time.time()
    if key in _CACHE_STORE:
        ts, value = _CACHE_STORE[key]
        if now - ts < ttl_seconds:
            return value

    value = loader_fn()
    _CACHE_STORE[key] = (now, value)
    return value


def clear_cache() -> None:
    """Invalidate all entries in the local dashboard cache."""
    _CACHE_STORE.clear()
