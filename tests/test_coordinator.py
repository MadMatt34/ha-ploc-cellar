"""Coordinator recovery and transactional storage regression tests."""
from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any, cast

import pytest
from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    HomeAssistantError,
)
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from ploc_cellar import coordinator as coordinator_module
from ploc_cellar.const import EVENT_SYNC_COMPLETED, SIGNAL_SYNC_COMPLETED
from ploc_cellar.coordinator import (
    PlocCellarCoordinator,
    UpdateFailed,
    _build_sync_changes,
    _log_stock_diagnostics,
    _validate_full_sync,
)
from ploc_cellar.models import Cellar, JsonValue, Rack, RackItem, Wine
from ploc_cellar.ploud import PloudAuthError, PLOUDCollections, PloudError


class _FakeStore:
    """Minimal asynchronous Store double with controllable read-back data."""

    def __init__(self) -> None:
        self.saved: dict[str, JsonValue] | None = None
        self.read_back: dict[str, JsonValue] | None = None
        self.save_error: Exception | None = None

    async def async_save(self, data: dict[str, JsonValue]) -> None:
        """Save a snapshot or raise the configured write error."""
        if self.save_error is not None:
            raise self.save_error
        self.saved = data
        if self.read_back is None:
            self.read_back = data

    async def async_load(self) -> dict[str, JsonValue] | None:
        """Return the configured persisted snapshot."""
        return self.read_back


class _FakeBus:
    """Capture Home Assistant events fired by the coordinator."""

    def __init__(self) -> None:
        self.events: list[tuple[str, dict[str, Any]]] = []

    def async_fire(self, event_type: str, event_data: dict[str, Any]) -> None:
        """Record an event and its payload."""
        self.events.append((event_type, event_data))


def _verify_event_loop_thread(_self: Any, _method: str) -> None:
    """Stand in for Home Assistant event-loop thread validation."""

def _async_run_hass_job(_self: Any, job: Any, *args: Any) -> Any:
    """Run synchronous dispatcher callbacks in the test event loop."""
    return job.target(*args)

def _coordinator(cellar: Cellar, store: _FakeStore) -> PlocCellarCoordinator:
    """Create a coordinator with only the dependencies used by tested methods."""
    coordinator = object.__new__(PlocCellarCoordinator)
    hass = type(
        "FakeHass",
        (),
        {
            "is_stopping": False,
            "data": {},
            "verify_event_loop_thread": _verify_event_loop_thread,
            "async_run_hass_job": _async_run_hass_job,
        },
    )()
    hass.bus = _FakeBus()
    coordinator.hass = cast(Any, hass)
    coordinator.store = cast(Any, store)
    coordinator.cellar = cellar
    coordinator._force_full_sync = False
    coordinator._sync_trigger = "recurring"
    coordinator.session = cast(Any, object())
    coordinator.entry_id = "test-entry"
    notifications: list[bool] = []

    def on_sync_completed() -> None:
        assert store.saved is not None
        notifications.append(True)

    async_dispatcher_connect(
        hass,
        f"{SIGNAL_SYNC_COMPLETED}_{coordinator.entry_id}",
        on_sync_completed,
    )
    hass.data["test_notifications"] = notifications
    coordinator.image_directory = Path("/tmp/ploc-cellar-test-images")
    coordinator.server = "https://ploud.example"
    coordinator.token = "token"
    coordinator.device = "device"
    coordinator.language = "fr"
    return coordinator



def test_stock_debug_logging_does_not_expose_individual_wines(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Debug diagnostics retain aggregate counts without wine names or IDs."""
    wine = Wine(
        id="private-wine-id",
        name="Private cellar wine",
        bottles=3,
        bottles_in_cellar=1,
        vintage=None,
        appellation=None,
        color=None,
        color_rgb=None,
        classification=None,
        region=None,
        country=None,
        grapes=None,
        cuvee=None,
        comment=None,
        alcohol_percent=None,
        service_temperature_min=None,
        service_temperature_max=None,
        bottle_format=None,
        bottle_volume_l=None,
        ploud_pid=None,
        domain=None,
        owner_id=None,
    )
    cellar = Cellar(wines={wine.id: wine})

    with caplog.at_level(logging.DEBUG, logger=coordinator_module.__name__):
        _log_stock_diagnostics("test", cellar)

    assert "wines=1" in caplog.text
    assert "Private cellar wine" not in caplog.text
    assert "private-wine-id" not in caplog.text

def test_sync_failure_logs_only_exception_category(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Server-controlled error details never reach coordinator logs or HA errors."""
    secret_detail = "private-wine-id account-token https://private.example/request"
    coordinator = _coordinator(Cellar(), _FakeStore())

    async def fail_sync(*args: Any, **kwargs: Any) -> Any:
        raise PloudError(secret_detail)

    monkeypatch.setattr(coordinator_module, "async_sync", fail_sync)

    with caplog.at_level(logging.ERROR, logger=coordinator_module.__name__):
        with pytest.raises(UpdateFailed, match="PLOUD synchronization failed") as err:
            asyncio.run(coordinator._async_update_data())

    assert secret_detail not in caplog.text
    assert "private-wine-id" not in caplog.text
    assert "account-token" not in caplog.text
    assert "private.example" not in caplog.text
    assert str(err.value) == "PLOUD synchronization failed"


def test_verified_save_rejects_mismatched_read_back() -> None:
    """A write is not committed when Store read-back differs from its payload."""
    store = _FakeStore()
    store.read_back = {"different": True}
    coordinator = _coordinator(Cellar(), store)
    payload: dict[str, JsonValue] = {"expected": True}

    with pytest.raises(HomeAssistantError, match="could not be verified"):
        asyncio.run(coordinator._async_save_verified(payload))

    assert store.saved == payload


def test_verified_save_rejects_write_error() -> None:
    """Store write errors propagate to the caller."""
    store = _FakeStore()
    store.save_error = OSError("disk full")
    coordinator = _coordinator(Cellar(), store)

    with pytest.raises(OSError, match="disk full"):
        asyncio.run(coordinator._async_save_verified({"cursor": 2}))


def test_incremental_orphan_recovery_commits_only_full_snapshot(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An unresolved delta reference is discarded and replaced by a full snapshot."""
    cellar = Cellar(
        cursor=123,
        initialized=True,
        stock_reconstruction_complete=True,
        rack_items={
            "orphan-slot": RackItem(
                id="orphan-slot",
                rack_id="missing-rack",
                wine_id="",
                row=1,
                column=1,
            )
        },
    )
    store = _FakeStore()
    coordinator = _coordinator(cellar, store)
    calls: list[int] = []
    full_snapshot: PLOUDCollections = {
        "Wines": [],
        "Racks": [],
        "RackItems": [],
        "Orders": [],
        "Owners": [],
    }

    async def fake_sync(
        session: Any,
        *,
        server: str,
        token: str,
        device: str,
        language: str,
        cursor: int,
    ) -> tuple[PLOUDCollections, int]:
        """Return an empty delta followed by an authoritative full snapshot."""
        calls.append(cursor)
        if cursor == 1:
            return full_snapshot, 456
        return {}, 124

    monkeypatch.setattr(coordinator_module, "async_sync", fake_sync)

    updated = asyncio.run(coordinator._async_update_data())

    assert calls == [123, 1]
    assert updated.rack_items == {}
    assert updated.cursor == 456
    assert updated.stock_reconstruction_complete is True
    assert coordinator.cellar is updated
    assert coordinator._force_full_sync is False
    assert store.saved == updated.to_storage()


def test_failed_full_recovery_keeps_previous_model_and_forces_retry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A failed fallback never publishes the partial delta candidate."""
    original = Cellar(
        cursor=123,
        initialized=True,
        stock_reconstruction_complete=True,
        rack_items={
            "orphan-slot": RackItem(
                id="orphan-slot",
                rack_id="missing-rack",
                wine_id="",
                row=1,
                column=1,
            )
        },
    )
    store = _FakeStore()
    coordinator = _coordinator(original, store)
    calls = 0

    async def fake_sync(
        session: Any,
        *,
        server: str,
        token: str,
        device: str,
        language: str,
        cursor: int,
    ) -> tuple[PLOUDCollections, int]:
        """Fail the full-sync recovery after returning the initial delta."""
        nonlocal calls
        calls += 1
        if cursor == 1:
            raise PloudError("full snapshot unavailable")
        return {}, 124

    monkeypatch.setattr(coordinator_module, "async_sync", fake_sync)

    with pytest.raises(UpdateFailed, match="PLOUD synchronization failed"):
        asyncio.run(coordinator._async_update_data())

    assert calls == 2
    assert coordinator.cellar is original
    assert coordinator.cellar.cursor == 123
    assert coordinator._force_full_sync is True
    assert store.saved is None



@pytest.mark.parametrize(
    "objects",
    [
        {},
        {"Wines": [], "Racks": [], "RackItems": [], "Orders": []},
        {"Wines": [], "Racks": [], "RackItems": [], "Owners": []},
    ],
)
def test_full_snapshot_requires_every_authoritative_collection(
    objects: PLOUDCollections,
) -> None:
    """A full snapshot is rejected when any stock-bearing collection is absent."""
    with pytest.raises(
        PloudError, match="missing one or more cellar collections"
    ):
        _validate_full_sync(objects)


def test_full_snapshot_accepts_all_required_collections() -> None:
    """An empty but complete snapshot is valid and distinct from a delta."""
    _validate_full_sync(
        {
            "Wines": [],
            "Racks": [],
            "RackItems": [],
            "Orders": [],
            "Owners": [],
        }
    )


def test_manual_partial_sync_reports_failed_refresh() -> None:
    """A failed coordinator refresh becomes a service-visible HA error."""
    coordinator = object.__new__(PlocCellarCoordinator)
    coordinator.last_update_success = False
    coordinator.last_exception = RuntimeError("PLOUD unavailable")
    coordinator._sync_trigger = "recurring"

    async def fake_refresh() -> None:
        assert coordinator._sync_trigger == "forced_incremental"

    coordinator.async_refresh = fake_refresh

    with pytest.raises(HomeAssistantError):
        asyncio.run(coordinator.async_force_sync())

    assert coordinator._sync_trigger == "recurring"


def test_manual_full_sync_finishes_after_one_complete_snapshot() -> None:
    """The full-sync request returns after one committed complete snapshot."""
    coordinator = object.__new__(PlocCellarCoordinator)
    coordinator._force_full_sync = True
    coordinator._sync_trigger = "recurring"
    coordinator.last_update_success = True
    coordinator.last_exception = None
    coordinator.data = Cellar()
    calls = 0

    async def fake_refresh() -> None:
        nonlocal calls
        assert coordinator._sync_trigger == "forced_full"
        calls += 1
        coordinator._force_full_sync = False

    coordinator.async_refresh = fake_refresh

    result = asyncio.run(coordinator.async_force_full_sync())

    assert calls == 1
    assert result is coordinator.data
    assert coordinator._force_full_sync is False



def test_full_sync_commits_only_a_complete_snapshot(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A valid full snapshot rebuilds the model and advances its cursor."""
    original = Cellar(cursor=123, initialized=True)
    store = _FakeStore()
    coordinator = _coordinator(original, store)
    coordinator._force_full_sync = True
    snapshot: PLOUDCollections = {
        "Wines": [],
        "Racks": [],
        "RackItems": [],
        "Orders": [],
        "Owners": [],
    }

    async def fake_sync(
        session: Any,
        *,
        server: str,
        token: str,
        device: str,
        language: str,
        cursor: int,
    ) -> tuple[PLOUDCollections, int]:
        assert cursor == 1
        return snapshot, 456

    monkeypatch.setattr(coordinator_module, "async_sync", fake_sync)

    updated = asyncio.run(coordinator._async_update_data())

    assert updated is coordinator.cellar
    assert updated.cursor == 456
    assert updated.initialized is True
    assert updated.stock_reconstruction_complete is True
    assert updated.stale is False
    assert updated.last_sync is not None
    assert store.saved == updated.to_storage()
    assert coordinator.hass.bus.events == [
        (
            EVENT_SYNC_COMPLETED,
            {
                "config_entry_id": "test-entry",
                "last_sync": updated.last_sync,
                "trigger": "recurring",
                "sync_type": "full",
                "changes": {
                    "wines": {"added": [], "updated": [], "deleted": []},
                    "racks": {"added": [], "updated": [], "deleted": []},
                    "rack_items": {"added": [], "updated": [], "deleted": []},
                    "orders": {"added": [], "updated": [], "deleted": []},
                },
                "change_counts": {
                    "wines": {"added": 0, "updated": 0, "deleted": 0},
                    "racks": {"added": 0, "updated": 0, "deleted": 0},
                    "rack_items": {"added": 0, "updated": 0, "deleted": 0},
                    "orders": {"added": 0, "updated": 0, "deleted": 0},
                },
            },
        )
    ]
    assert coordinator.hass.data["test_notifications"] == [True]


def test_image_cache_is_not_pruned_when_inventory_persistence_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An uncommitted candidate must never trigger destructive image cleanup."""
    original = Cellar(cursor=123, initialized=True)
    store = _FakeStore()
    store.save_error = OSError("disk full")
    coordinator = _coordinator(original, store)
    coordinator._force_full_sync = True
    snapshot: PLOUDCollections = {
        "Wines": [],
        "Racks": [],
        "RackItems": [],
        "Orders": [],
        "Owners": [],
    }
    image_sync_called = False

    async def fake_sync(*args: Any, **kwargs: Any) -> tuple[PLOUDCollections, int]:
        return snapshot, 456

    async def fake_image_sync(*args: Any, **kwargs: Any) -> None:
        nonlocal image_sync_called
        image_sync_called = True

    monkeypatch.setattr(coordinator_module, "async_sync", fake_sync)
    monkeypatch.setattr(coordinator_module, "async_sync_images", fake_image_sync)

    with pytest.raises(UpdateFailed, match="PLOUD synchronization failed"):
        asyncio.run(coordinator._async_update_data())

    assert image_sync_called is False
    assert coordinator.cellar is original
    assert coordinator.hass.bus.events == []
    assert coordinator.hass.data["test_notifications"] == []


def test_unexpected_image_cache_error_does_not_invalidate_committed_inventory(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Image-cache failures cannot turn a verified inventory commit into a failure."""
    original = Cellar(cursor=123, initialized=True)
    store = _FakeStore()
    coordinator = _coordinator(original, store)
    coordinator._force_full_sync = True
    snapshot: PLOUDCollections = {
        "Wines": [],
        "Racks": [],
        "RackItems": [],
        "Orders": [],
        "Owners": [],
    }

    async def fake_sync(*args: Any, **kwargs: Any) -> tuple[PLOUDCollections, int]:
        return snapshot, 456

    async def failing_image_sync(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("unexpected cache failure")

    monkeypatch.setattr(coordinator_module, "async_sync", fake_sync)
    monkeypatch.setattr(coordinator_module, "async_sync_images", failing_image_sync)

    updated = asyncio.run(coordinator._async_update_data())

    assert updated is coordinator.cellar
    assert updated.stale is False
    assert updated.cursor == 456
    assert store.saved == updated.to_storage()


def test_partial_sync_commits_delta_and_preserves_reconstruction_state(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A valid delta advances the cursor without downgrading stock completeness."""
    original = Cellar(
        cursor=123,
        initialized=True,
        stock_reconstruction_complete=True,
    )
    store = _FakeStore()
    coordinator = _coordinator(original, store)

    async def fake_sync(
        session: Any,
        *,
        server: str,
        token: str,
        device: str,
        language: str,
        cursor: int,
    ) -> tuple[PLOUDCollections, int]:
        assert cursor == 123
        return {}, 124

    monkeypatch.setattr(coordinator_module, "async_sync", fake_sync)

    updated = asyncio.run(coordinator._async_update_data())

    assert updated.cursor == 124
    assert updated.stock_reconstruction_complete is True
    assert updated.stale is False
    assert coordinator.cellar is updated
    assert store.saved == updated.to_storage()
    assert coordinator.hass.bus.events == [
        (
            EVENT_SYNC_COMPLETED,
            {
                "config_entry_id": "test-entry",
                "last_sync": updated.last_sync,
                "trigger": "recurring",
                "sync_type": "incremental",
                "changes": {
                    "wines": {"added": [], "updated": [], "deleted": []},
                    "racks": {"added": [], "updated": [], "deleted": []},
                    "rack_items": {"added": [], "updated": [], "deleted": []},
                    "orders": {"added": [], "updated": [], "deleted": []},
                },
                "change_counts": {
                    "wines": {"added": 0, "updated": 0, "deleted": 0},
                    "racks": {"added": 0, "updated": 0, "deleted": 0},
                    "rack_items": {"added": 0, "updated": 0, "deleted": 0},
                    "orders": {"added": 0, "updated": 0, "deleted": 0},
                },
            },
        )
    ]
    assert coordinator.hass.data["test_notifications"] == [True]


def test_invalid_full_snapshot_does_not_replace_cached_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A malformed full snapshot leaves the validated cache and cursor intact."""
    original = Cellar(cursor=123, initialized=True, stale=False)
    store = _FakeStore()
    coordinator = _coordinator(original, store)
    coordinator._force_full_sync = True

    async def fake_sync(
        session: Any,
        *,
        server: str,
        token: str,
        device: str,
        language: str,
        cursor: int,
    ) -> tuple[PLOUDCollections, int]:
        assert cursor == 1
        return {"Wines": []}, 456

    monkeypatch.setattr(coordinator_module, "async_sync", fake_sync)

    with pytest.raises(UpdateFailed, match="PLOUD synchronization failed"):
        asyncio.run(coordinator._async_update_data())

    assert coordinator.cellar is original
    assert coordinator.cellar.cursor == 123
    assert coordinator.cellar.stale is True
    assert store.saved is None


def test_authentication_failure_requests_config_entry_reauth(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An expired PLOUD token is surfaced as a Home Assistant auth failure."""
    original = Cellar(cursor=123, initialized=True)
    coordinator = _coordinator(original, _FakeStore())

    async def fake_sync(
        session: Any,
        *,
        server: str,
        token: str,
        device: str,
        language: str,
        cursor: int,
    ) -> tuple[PLOUDCollections, int]:
        raise PloudAuthError("invalid access token")

    monkeypatch.setattr(coordinator_module, "async_sync", fake_sync)

    with pytest.raises(ConfigEntryAuthFailed):
        asyncio.run(coordinator._async_update_data())

    assert coordinator.cellar is original
    assert coordinator.cellar.stale is True


def test_sync_change_summary_detects_additions_updates_and_deletions() -> None:
    """The event diff compares committed object state, not received records."""
    before = Cellar(racks={
        "kept": Rack(id="kept", name="Before"),
        "removed": Rack(id="removed", name="Removed"),
    })
    after = Cellar(racks={
        "kept": Rack(id="kept", name="After"),
        "added": Rack(id="added", name="Added"),
    })

    assert _build_sync_changes(before, after)["racks"] == {
        "added": ["added"],
        "updated": ["kept"],
        "deleted": ["removed"],
    }


def test_slow_image_cache_does_not_block_inventory_publication(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The committed inventory and sync event publish after the image budget."""
    store = _FakeStore()
    coordinator = _coordinator(Cellar(), store)
    snapshot: PLOUDCollections = {
        "Wines": [],
        "Racks": [],
        "RackItems": [],
        "Orders": [],
        "Owners": [],
    }

    async def fake_sync(
        session: Any,
        *,
        server: str,
        token: str,
        device: str,
        language: str,
        cursor: int,
    ) -> tuple[PLOUDCollections, int]:
        assert cursor == 1
        return snapshot, 456

    async def slow_images(*args: Any, **kwargs: Any) -> None:
        await asyncio.sleep(1)

    monkeypatch.setattr(coordinator_module, "async_sync", fake_sync)
    monkeypatch.setattr(coordinator_module, "async_sync_images", slow_images)
    monkeypatch.setattr(coordinator_module, "_IMAGE_SYNC_TIMEOUT_SECONDS", 0.01)

    updated = asyncio.run(coordinator._async_update_data())

    assert updated is coordinator.cellar
    assert updated.initialized is True
    assert store.saved == updated.to_storage()
    assert len(coordinator.hass.bus.events) == 1
    assert coordinator.hass.bus.events[0][0] == EVENT_SYNC_COMPLETED
    assert coordinator.hass.data["test_notifications"] == [True]
