"""Register and serve the bundled Ploc Cellar Lovelace cards."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import TypedDict, TypeGuard

from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace import LovelaceData
from homeassistant.components.lovelace.const import MODE_STORAGE
from homeassistant.components.lovelace.resources import ResourceStorageCollection
from homeassistant.core import HomeAssistant
from homeassistant.util.hass_dict import HassKey

_LOGGER = logging.getLogger(__name__)

FRONTEND_RESOURCE_URL = "/ploc_cellar/ploc-cellar-card.js"
FRONTEND_RESOURCE_TYPE = "module"

# Home Assistant declares this key as HassKey[LovelaceData] in
# lovelace.const. Re-declare the same typed key locally because that module's
# TYPE_CHECKING-only circular import leaves the exported key unknown to Pyright.
LOVELACE_DATA: HassKey[LovelaceData] = HassKey("lovelace")


class LovelaceResource(TypedDict):
    """Validated shape of a Lovelace resource item."""

    id: str
    url: str
    type: str


def _is_lovelace_resource(item: object) -> TypeGuard[LovelaceResource]:
    """Validate the fields used from a Lovelace resource item."""
    if not isinstance(item, dict):
        return False

    return (
        isinstance(item.get("id"), str)
        and isinstance(item.get("url"), str)
        and isinstance(item.get("type"), str)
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
    lovelace_data: LovelaceData = hass.data[LOVELACE_DATA]
    if lovelace_data.resource_mode != MODE_STORAGE:
        _LOGGER.warning(
            "Ploc Cellar cards cannot be registered automatically because "
            "Lovelace resources are configured in YAML mode. Add a module "
            "resource with URL %s to the Lovelace YAML configuration.",
            FRONTEND_RESOURCE_URL,
        )
        return

    resources = lovelace_data.resources
    if not isinstance(resources, ResourceStorageCollection):
        _LOGGER.error(
            "Lovelace is in storage mode but its resource collection is not "
            "a storage collection; Ploc Cellar cards were not registered"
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
