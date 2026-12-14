"""Tests for the bundled Ploc Cellar Lovelace frontend."""
from __future__ import annotations

from pathlib import Path

from homeassistant.components.lovelace import LOVELACE_DATA
from homeassistant.components.lovelace.resources import ResourceStorageCollection
from homeassistant.core import HomeAssistant



async def test_frontend_bundle_is_served_and_registered(hass: HomeAssistant) -> None:
    """The bundle is exposed and registered as a Lovelace module."""
    from homeassistant.setup import async_setup_component
    from ploc_cellar.frontend import (
        FRONTEND_RESOURCE_URL,
        async_register_lovelace_resource,
        async_setup_frontend,
    )

    assert await async_setup_component(hass, "lovelace", {})
    await async_setup_frontend(hass)

    bundle_path = (
        Path(__file__).parents[1]
        / "custom_components"
        / "ploc_cellar"
        / "www"
        / "ploc-cellar-card.js"
    )
    assert bundle_path.is_file()

    resources = hass.data[LOVELACE_DATA].resources
    assert isinstance(resources, ResourceStorageCollection)
    matches = [
        item for item in resources.async_items()
        if item.get("url") == FRONTEND_RESOURCE_URL
    ]
    assert len(matches) == 1
    assert matches[0]["type"] == "module"


async def test_frontend_resource_registration_is_idempotent(
    hass: HomeAssistant,
) -> None:
    """Repeated setup reuses the same Lovelace resource."""
    from homeassistant.setup import async_setup_component
    from ploc_cellar.frontend import (
        FRONTEND_RESOURCE_URL,
        async_register_lovelace_resource,
        async_setup_frontend,
    )

    assert await async_setup_component(hass, "lovelace", {})
    await async_setup_frontend(hass)
    resources = hass.data[LOVELACE_DATA].resources
    assert isinstance(resources, ResourceStorageCollection)
    first_id = next(
        item["id"] for item in resources.async_items()
        if item.get("url") == FRONTEND_RESOURCE_URL
    )

    # Registering again must reuse the existing resource, not create a duplicate.
    await async_register_lovelace_resource(hass)
    second_id = next(
        item["id"] for item in resources.async_items()
        if item.get("url") == FRONTEND_RESOURCE_URL
    )
    assert second_id == first_id
