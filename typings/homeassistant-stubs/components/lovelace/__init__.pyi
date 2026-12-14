"""Typed overlay for Home Assistant Lovelace data."""

from homeassistant.components.lovelace.const import LOVELACE_DATA, MODE_STORAGE
from homeassistant.components.lovelace.resources import (
    ResourceStorageCollection,
    ResourceYAMLCollection,
)


class LovelaceData:
    """Data stored by the Lovelace integration."""

    resource_mode: str
    resources: ResourceYAMLCollection | ResourceStorageCollection


__all__ = ["LOVELACE_DATA", "MODE_STORAGE", "LovelaceData"]
