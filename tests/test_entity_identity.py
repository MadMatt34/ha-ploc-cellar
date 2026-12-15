"""Tests for stable per-config-entry device and entity identities."""
from __future__ import annotations

from types import SimpleNamespace
from typing import cast

from ploc_cellar.const import DOMAIN
from ploc_cellar.entity import get_entity_identity
from ploc_cellar.types import PlocCellarConfigEntry


def test_entry_identity_is_used_for_device_and_entity_registry() -> None:
    """Each entry's unique ID scopes its device and all entity IDs."""
    entry = SimpleNamespace(entry_id="entry-id", unique_id="device-uuid")

    identity = get_entity_identity(cast(PlocCellarConfigEntry, entry))

    assert identity.device_info["identifiers"] == {(DOMAIN, "device-uuid")}
    assert identity.unique_id("ploc_cellar_summary") == (
        "ploc_cellar_summary_device-uuid"
    )


def test_entry_id_is_used_when_config_entry_has_no_unique_id() -> None:
    """The config entry ID provides a deterministic fallback identity."""
    entry = SimpleNamespace(entry_id="entry-without-unique-id", unique_id=None)

    identity = get_entity_identity(cast(PlocCellarConfigEntry, entry))

    assert identity.device_info["identifiers"] == {
        (DOMAIN, "entry-without-unique-id")
    }
    assert identity.unique_id("ploc_cellar_summary") == (
        "ploc_cellar_summary_entry-without-unique-id"
    )


def test_different_entries_receive_independent_registry_identities() -> None:
    """Separate config entries cannot collide in the device or entity registry."""
    first = SimpleNamespace(entry_id="first-entry", unique_id="first-device")
    second = SimpleNamespace(entry_id="second-entry", unique_id="second-device")

    first_identity = get_entity_identity(cast(PlocCellarConfigEntry, first))
    second_identity = get_entity_identity(cast(PlocCellarConfigEntry, second))

    assert first_identity.device_info["identifiers"].isdisjoint(
        second_identity.device_info["identifiers"]
    )
    assert first_identity.unique_id("ploc_cellar_summary") != (
        second_identity.unique_id("ploc_cellar_summary")
    )
