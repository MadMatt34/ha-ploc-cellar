"""Config-entry deletion removes only its own persistent cellar data."""
from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any, cast

import ploc_cellar


class _FakeStore:
    """Capture the Home Assistant Store key and removal call."""

    def __init__(self, key: str) -> None:
        self.key = key
        self.removed = False

    async def async_remove(self) -> None:
        self.removed = True


class _FakeConfig:
    """Build paths under a deterministic Home Assistant configuration root."""

    @staticmethod
    def path(*parts: str) -> str:
        return str(Path("/config").joinpath(*parts))


class _FakeHass:
    """Provide the path and executor APIs used by entry cleanup."""

    def __init__(self) -> None:
        self.config: Any = _FakeConfig()
        self.removed_paths: list[Path] = []

    async def async_add_executor_job(self, function: Any, *args: Any) -> Any:
        self.removed_paths.append(Path(args[0]))
        return function(*args)


def test_remove_entry_deletes_its_store_and_image_cache(
    monkeypatch: Any,
) -> None:
    """Deleting one entry removes its Store and image directory, not another."""
    stores: list[_FakeStore] = []
    removed_image_caches: list[Path] = []

    def store_factory(
        hass: Any,
        version: int,
        key: str,
        *,
        atomic_writes: bool,
    ) -> _FakeStore:
        assert version == 1
        assert atomic_writes is True
        store = _FakeStore(key)
        stores.append(store)
        return store

    monkeypatch.setattr(ploc_cellar, "Store", store_factory)
    monkeypatch.setattr(
        ploc_cellar,
        "remove_image_cache",
        lambda path: removed_image_caches.append(path),
    )

    hass = _FakeHass()
    entry = type("Entry", (), {"entry_id": "entry-to-remove"})()

    asyncio.run(ploc_cellar.async_remove_entry(cast(Any, hass), cast(Any, entry)))

    assert len(stores) == 1
    assert stores[0].key == "ploc_cellar.cellar.entry-to-remove"
    assert stores[0].removed is True
    assert removed_image_caches == [
        Path("/config/.storage/ploc_cellar/entry-to-remove")
    ]


class _FakeSession:
    """Track detachment of one config entry's private HTTP session."""

    def __init__(self) -> None:
        self.detached = False

    def detach(self) -> None:
        self.detached = True


def test_unload_entry_detaches_private_session_only_after_platform_unload() -> None:
    """A session remains available if HA refuses to unload the platforms."""
    session = _FakeSession()
    runtime = type("Runtime", (), {"session": session})()
    entry = type("Entry", (), {"runtime_data": runtime})()

    class _ConfigEntries:
        async def async_unload_platforms(
            self, config_entry: Any, platforms: Any
        ) -> bool:
            return False

    hass = type("Hass", (), {"config_entries": _ConfigEntries()})()

    unloaded = asyncio.run(
        ploc_cellar.async_unload_entry(cast(Any, hass), cast(Any, entry))
    )

    assert unloaded is False
    assert session.detached is False


def test_unload_entry_detaches_private_session_after_successful_platform_unload() -> None:
    """A successfully unloaded config entry releases its private HTTP session."""
    session = _FakeSession()
    runtime = type("Runtime", (), {"session": session})()
    entry = type("Entry", (), {"runtime_data": runtime})()

    class _ConfigEntries:
        async def async_unload_platforms(
            self, config_entry: Any, platforms: Any
        ) -> bool:
            return True

    hass = type("Hass", (), {"config_entries": _ConfigEntries()})()

    unloaded = asyncio.run(
        ploc_cellar.async_unload_entry(cast(Any, hass), cast(Any, entry))
    )

    assert unloaded is True
    assert session.detached is True
