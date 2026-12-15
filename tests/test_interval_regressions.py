"""Regression tests for synchronization interval normalization."""
from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest
from ploc_cellar.config_flow import PlocCellarOptionsFlow
from ploc_cellar.const import (
    CONF_LANGUAGE,
    CONF_SCAN_INTERVAL_HOURS,
    DEFAULT_SCAN_INTERVAL_HOURS,
)
from ploc_cellar.interval import (
    get_scan_interval_hours,
    normalize_scan_interval_hours,
)


@pytest.mark.parametrize(
    ("value", "expected"), [(1.0, 1), (3.0, 3), (24.0, 24), (3, 3)]
)
def test_whole_number_interval_is_normalized_to_int(
    value: object, expected: int
) -> None:
    """Whole-number selector floats and integers normalize to an int."""
    result = normalize_scan_interval_hours(value)

    assert result == expected
    assert type(result) is int


@pytest.mark.parametrize(
    "value", [0.0, 25.0, 3.5, True, False, "3", float("nan"), float("inf")]
)
def test_invalid_interval_cannot_be_normalized(value: object) -> None:
    """Fractional, out-of-range and non-numeric values are rejected."""
    with pytest.raises(ValueError):
        normalize_scan_interval_hours(value)


@pytest.mark.parametrize("value", [1.0, 3.0, 24.0])
def test_stored_whole_number_float_interval_is_accepted(value: float) -> None:
    """Whole-number values returned by NumberSelector remain effective."""
    assert get_scan_interval_hours({CONF_SCAN_INTERVAL_HOURS: value}) == int(value)


def test_options_flow_persists_selector_float_as_integer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Options flow normalizes the selector's float before saving."""
    flow = PlocCellarOptionsFlow()
    entry = SimpleNamespace(options={})
    monkeypatch.setattr(
        PlocCellarOptionsFlow,
        "config_entry",
        property(lambda self: entry),
        raising=False,
    )
    monkeypatch.setattr(
        PlocCellarOptionsFlow,
        "async_create_entry",
        lambda self, *, title, data: {"title": title, "data": data},
    )

    result = asyncio.run(
        flow.async_step_init(
            {
                CONF_SCAN_INTERVAL_HOURS: 3.0,
                CONF_LANGUAGE: "fr",
            }
        )
    )

    assert result["data"] == {
        CONF_SCAN_INTERVAL_HOURS: 3,
        CONF_LANGUAGE: "fr",
    }
    assert type(result["data"][CONF_SCAN_INTERVAL_HOURS]) is int


def test_invalid_stored_interval_uses_default() -> None:
    """A malformed stored value falls back to the integration default."""
    assert get_scan_interval_hours(
        {CONF_SCAN_INTERVAL_HOURS: 3.5}
    ) == DEFAULT_SCAN_INTERVAL_HOURS


def test_missing_hour_interval_uses_default_without_legacy_fallback() -> None:
    """An old minute-based option is ignored rather than converted."""
    assert get_scan_interval_hours({"scan_interval": 240}) == (
        DEFAULT_SCAN_INTERVAL_HOURS
    )
