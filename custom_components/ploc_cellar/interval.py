"""Synchronization interval validation and legacy-option migration."""
from __future__ import annotations

from collections.abc import Mapping

from .const import (
    CONF_SCAN_INTERVAL,
    CONF_SCAN_INTERVAL_HOURS,
    DEFAULT_SCAN_INTERVAL_HOURS,
    LEGACY_MAX_SCAN_INTERVAL_MINUTES,
    LEGACY_MIN_SCAN_INTERVAL_MINUTES,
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
    """Return a validated interval in hours, migrating legacy minute values."""
    if CONF_SCAN_INTERVAL_HOURS in options:
        try:
            return normalize_scan_interval_hours(options[CONF_SCAN_INTERVAL_HOURS])
        except ValueError:
            return DEFAULT_SCAN_INTERVAL_HOURS

    # Older releases stored the interval as minutes under CONF_SCAN_INTERVAL.
    # Round to the nearest whole hour (half hours round up) for the new selector.
    raw_minutes = options.get(CONF_SCAN_INTERVAL)
    if (
        isinstance(raw_minutes, int)
        and not isinstance(raw_minutes, bool)
        and LEGACY_MIN_SCAN_INTERVAL_MINUTES
        <= raw_minutes
        <= LEGACY_MAX_SCAN_INTERVAL_MINUTES
    ):
        return min(
            MAX_SCAN_INTERVAL_HOURS,
            max(MIN_SCAN_INTERVAL_HOURS, (raw_minutes + 30) // 60),
        )

    return DEFAULT_SCAN_INTERVAL_HOURS
