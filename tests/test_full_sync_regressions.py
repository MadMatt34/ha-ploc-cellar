"""Regression tests for bounded manual full synchronization."""
from __future__ import annotations

import asyncio

import pytest
from homeassistant.exceptions import HomeAssistantError

from ploc_cellar.coordinator import PlocCellarCoordinator
from ploc_cellar.models import Cellar


def _coordinator() -> PlocCellarCoordinator:
    """Build the minimum coordinator state needed by the public method."""
    coordinator = object.__new__(PlocCellarCoordinator)
    coordinator._force_full_sync = True
    coordinator._sync_trigger = "recurring"
    coordinator.last_update_success = True
    coordinator.last_exception = None
    coordinator.data = Cellar()
    return coordinator


def test_manual_full_sync_refreshes_once_and_returns_committed_data() -> None:
    """A completed full snapshot ends the request after one refresh."""
    coordinator = _coordinator()
    calls = 0

    async def refresh_once() -> None:
        nonlocal calls
        calls += 1
        assert coordinator._sync_trigger == "forced_full"
        coordinator._force_full_sync = False

    coordinator.async_refresh = refresh_once

    result = asyncio.run(coordinator.async_force_full_sync())

    assert calls == 1
    assert result is coordinator.data
    assert coordinator._force_full_sync is False
    assert coordinator._sync_trigger == "recurring"


def test_manual_full_sync_fails_if_refresh_does_not_run() -> None:
    """An unloaded coordinator's no-op refresh cannot cause an infinite loop."""
    coordinator = _coordinator()
    calls = 0

    async def unloaded_refresh() -> None:
        nonlocal calls
        calls += 1
        # Mirrors DataUpdateCoordinator's no-op after shutdown: the flag and
        # last_update_success remain unchanged.

    coordinator.async_refresh = unloaded_refresh

    with pytest.raises(HomeAssistantError):
        asyncio.run(coordinator.async_force_full_sync())

    assert calls == 1
    assert coordinator._force_full_sync is True
    assert coordinator._sync_trigger == "recurring"


def test_manual_full_sync_reports_refresh_failure_and_resets_trigger() -> None:
    """A failed refresh is surfaced and the trigger is reset in all cases."""
    coordinator = _coordinator()
    coordinator.last_update_success = False
    coordinator.last_exception = RuntimeError("PLOUD unavailable")
    calls = 0

    async def failed_refresh() -> None:
        nonlocal calls
        calls += 1

    coordinator.async_refresh = failed_refresh

    with pytest.raises(HomeAssistantError):
        asyncio.run(coordinator.async_force_full_sync())

    assert calls == 1
    assert coordinator._force_full_sync is True
    assert coordinator._sync_trigger == "recurring"
