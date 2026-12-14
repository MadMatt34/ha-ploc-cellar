"""Register and serve the bundled Ploc Cellar Lovelace cards."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Protocol, TypedDict, TypeGuard

from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace.const import MODE_STORAGE
from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

FRONTEND_RESOURCE_URL = "/ploc_cellar/ploc-cellar-card.js"
FRONTEND_RESOURCE_TYPE = "module"
LOVELACE_DATA_KEY = "lovelace"


class LovelaceResource(TypedDict):
    """Validated shape of a Lovelace resource item."""

    id: str
    url: str
    type: str


class LovelaceResourceCollection(Protocol):
    """Typed interface for Home Assistant's Lovelace resource collection."""

    async def async_get_info(self) -> dict[str, int]:
        """Load the collection from storage."""

    def async_items(self) -> list[object]:
        """Return the current resources."""

    async def async_create_item(self, data: dict[str, str]) -> object:
        """Create a resource."""

    async def async_update_item(
        self, item_id: str, updates: dict[str, str]
    ) -> object:
        """Update a resource."""


class LovelaceData(Protocol):
    """Typed interface for the Lovelace data stored by Home Assistant."""

    resource_mode: str
    resources: object


def _is_lovelace_data(item: object) -> TypeGuard[LovelaceData]:
    """Validate the Lovelace data needed by this integration."""
    return (
        getattr(item, "resource_mode", None) in (MODE_STORAGE, "yaml")
        and hasattr(item, "resources")
    )


def _is_resource_collection(item: object) -> TypeGuard[LovelaceResourceCollection]:
    """Validate the storage collection operations used by this integration."""
    return (
        callable(getattr(item, "async_get_info", None))
        and callable(getattr(item, "async_items", None))
        and callable(getattr(item, "async_create_item", None))
        and callable(getattr(item, "async_update_item", None))
    )


def _is_lovelace_resource(item: object) -> TypeGuard[LovelaceResource]:
    """Validate the fields used from a Lovelace resource item."""
    if not isinstance(item, dict):
        return False

    resource_id: object = item["id"] if "id" in item else None
    resource_url: object = item["url"] if "url" in item else None
    resource_type: object = item["type"] if "type" in item else None
    return (
        isinstance(resource_id, str)
        and isinstance(resource_url, str)
        and isinstance(resource_type, str)
    )


async def async_setup_frontend(hass: HomeAssistant) -> None:
    """Serve the bundled frontend and register its Lovelace resource."""
    bundle_path = Path(__file__).parent / "www" / "ploc-cellar-card.js"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(FRONTEND_RESOURCE_URL, str(bundle_path), False)]
    )

    await async_register_lovelace_resource(hass)


async def async_register_lovelace_resource(hass: HomeAssistant) -> None:
    """Register the card bundle once in the Lovelace resource collection."""
    # Home Assistant stores LovelaceData under its documented domain key. The
    # integration validates the runtime object before using this internal API;
    # the upstream HassKey annotation currently resolves to Unknown in Pyright.
    lovelace_data: object = hass.data.get(LOVELACE_DATA_KEY)
    if not _is_lovelace_data(lovelace_data):
        _LOGGER.error(
            "Lovelace data is not available; Ploc Cellar cards were not registered"
        )
        return

    if lovelace_data.resource_mode != MODE_STORAGE:
        _LOGGER.warning(
            "Ploc Cellar cards cannot be registered automatically because "
            "Lovelace resources are configured in YAML mode. Add a module "
            "resource with URL %s to the Lovelace YAML configuration.",
            FRONTEND_RESOURCE_URL,
        )
        return

    resources = lovelace_data.resources
    if not _is_resource_collection(resources):
        _LOGGER.error(
            "Lovelace is in storage mode but its resource collection does not "
            "provide the required storage operations; Ploc Cellar cards were "
            "not registered"
        )
        return

    await resources.async_get_info()
    existing: LovelaceResource | None = next(
        (
            item
            for raw_item in resources.async_items()
            if _is_lovelace_resource(raw_item)
            for item in (raw_item,)
            if item["url"] == FRONTEND_RESOURCE_URL
        ),
        None,
    )
    if existing is None:
        await resources.async_create_item(
            {"res_type": FRONTEND_RESOURCE_TYPE, "url": FRONTEND_RESOURCE_URL}
        )
    elif existing["type"] != FRONTEND_RESOURCE_TYPE:
        await resources.async_update_item(
            existing["id"], {"res_type": FRONTEND_RESOURCE_TYPE}
        )
