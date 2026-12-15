"""Synchronization interval validation and defaults."""
from __future__ import annotations

from collections.abc import Mapping

from .const import (
    CONF_SCAN_INTERVAL_HOURS,
    DEFAULT_SCAN_INTERVAL_HOURS,
    MAX_SCAN_INTERVAL_HOURS,
    MIN_SCAN_INTERVAL_HOURS,
)


def normalize_scan_interval_hours(value: object) -> int:
    """Validate and normalize a whole-number interval in hours."""
    if isinstance(value, bool):
        raise ValueError("Synchronization interval must be a whole number")

    if isinstance(value, int):
        hours = value
    elif isinstance(value, float) and value.is_integer():
        hours = int(value)
    else:
        raise ValueError("Synchronization interval must be a whole number")

    if not MIN_SCAN_INTERVAL_HOURS <= hours <= MAX_SCAN_INTERVAL_HOURS:
        raise ValueError("Synchronization interval is outside the supported range")

    return hours


def get_scan_interval_hours(options: Mapping[str, object]) -> int:
    """Return the configured whole-hour interval or its default."""
    try:
        return normalize_scan_interval_hours(options.get(CONF_SCAN_INTERVAL_HOURS))
    except ValueError:
        return DEFAULT_SCAN_INTERVAL_HOURS
