"""Per-config-entry Home Assistant device and entity identities."""
from __future__ import annotations

from dataclasses import dataclass

from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN
from .types import PlocCellarConfigEntry


@dataclass(frozen=True, slots=True)
class PlocCellarEntityIdentity:
    """Provide deterministic device and entity identities for one config entry."""

    device_info: DeviceInfo
    unique_id_suffix: str

    def unique_id(self, base_unique_id: str) -> str:
        """Return a unique ID scoped to this config entry."""
        return f"{base_unique_id}_{self.unique_id_suffix}"


def get_entity_identity(
    entry: PlocCellarConfigEntry,
) -> PlocCellarEntityIdentity:
    """Build the device identity directly from the config entry."""
    entry_identifier = entry.unique_id or entry.entry_id
    return PlocCellarEntityIdentity(
        device_info=DeviceInfo(
            identifiers={(DOMAIN, entry_identifier)},
            translation_key="cellar",
            manufacturer="PLOC",
        ),
        unique_id_suffix=entry_identifier,
    )
