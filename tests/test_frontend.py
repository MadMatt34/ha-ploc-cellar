"""Tests for the bundled Ploc Cellar Lovelace frontend."""
from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest
from homeassistant.components.lovelace import LOVELACE_DATA
from homeassistant.components.lovelace.const import MODE_STORAGE
from ploc_cellar import frontend


class _HTTP:
    """Record static paths registered by the integration."""

    def __init__(self) -> None:
        self.static_paths: list[object] = []

    async def async_register_static_paths(self, paths: list[object]) -> None:
        """Record registered static paths."""
        self.static_paths.extend(paths)


class _ResourceStorageCollection:
    """Small in-memory implementation of the Lovelace resource collection."""

    def __init__(self, items: list[dict[str, str]] | None = None) -> None:
        self.items = items or []

    async def async_get_info(self) -> dict[str, int]:
        """Return the number of registered resources."""
        return {"resources": len(self.items)}

    def async_items(self) -> list[dict[str, str]]:
        """Return registered resources."""
        return self.items

    async def async_create_item(self, data: dict[str, str]) -> dict[str, str]:
        """Create a resource and return its stored representation."""
        item = {
            "id": str(len(self.items) + 1),
            "url": data["url"],
            "type": data["res_type"],
        }
        self.items.append(item)
        return item

    async def async_update_item(
        self, item_id: str, updates: dict[str, str]
    ) -> dict[str, str]:
        """Update an existing resource."""
        item = next(item for item in self.items if item["id"] == item_id)
        item["type"] = updates["res_type"]
        return item


def _hass(
    resources: _ResourceStorageCollection, resource_mode: str = MODE_STORAGE
) -> SimpleNamespace:
    """Build the Home Assistant surface used by frontend setup."""
    return SimpleNamespace(
        http=_HTTP(),
        data={
            LOVELACE_DATA: SimpleNamespace(
                resource_mode=resource_mode,
                resources=resources,
            )
        },
    )


@pytest.fixture
def resource_collection(monkeypatch: pytest.MonkeyPatch) -> None:
    """Replace the HA collection class with the focused in-memory test double."""
    monkeypatch.setattr(
        frontend, "ResourceStorageCollection", _ResourceStorageCollection
    )


def test_frontend_bundle_is_served_and_registered(
    resource_collection: None,
) -> None:
    """The bundle is exposed and registered as a Lovelace module."""
    resources = _ResourceStorageCollection()
    hass = _hass(resources)

    asyncio.run(frontend.async_setup_frontend(hass))

    bundle_path = (
        Path(__file__).parents[1]
        / "custom_components"
        / "ploc_cellar"
        / "www"
        / "ploc-cellar-card.js"
    )
    assert bundle_path.is_file()
    assert len(hass.http.static_paths) == 1
    static_path = hass.http.static_paths[0]
    assert static_path.url_path == frontend.FRONTEND_RESOURCE_URL
    assert static_path.path == str(bundle_path)
    assert static_path.cache_headers is False
    assert len(resources.items) == 1
    assert resources.items[0]["url"] == frontend.FRONTEND_RESOURCE_URL
    assert resources.items[0]["type"] == "module"


def test_frontend_resource_registration_is_idempotent(
    resource_collection: None,
) -> None:
    """Repeated setup reuses the existing Lovelace resource."""
    resources = _ResourceStorageCollection()
    hass = _hass(resources)

    asyncio.run(frontend.async_setup_frontend(hass))
    first_id = resources.items[0]["id"]

    asyncio.run(frontend.async_register_lovelace_resource(hass))

    assert len(resources.items) == 1
    assert resources.items[0]["id"] == first_id


def test_frontend_resource_registration_corrects_resource_type(
    resource_collection: None,
) -> None:
    """An existing URL with the wrong type is corrected in place."""
    resources = _ResourceStorageCollection(
        [{"id": "existing", "url": frontend.FRONTEND_RESOURCE_URL, "type": "js"}]
    )
    hass = _hass(resources)

    asyncio.run(frontend.async_register_lovelace_resource(hass))

    assert resources.items == [
        {
            "id": "existing",
            "url": frontend.FRONTEND_RESOURCE_URL,
            "type": "module",
        }
    ]


def test_frontend_yaml_mode_logs_manual_resource_instructions(
    resource_collection: None, caplog: pytest.LogCaptureFixture
) -> None:
    """YAML mode serves the bundle but leaves resource configuration untouched."""
    resources = _ResourceStorageCollection()
    hass = _hass(resources, resource_mode="yaml")

    asyncio.run(frontend.async_setup_frontend(hass))

    assert len(hass.http.static_paths) == 1
    assert resources.items == []
    assert frontend.FRONTEND_RESOURCE_URL in caplog.text
    assert "YAML mode" in caplog.text
