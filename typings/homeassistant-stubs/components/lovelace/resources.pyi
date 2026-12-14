"""Typed overlay for Home Assistant Lovelace resource storage APIs."""


class ResourceYAMLCollection:
    """YAML-backed Lovelace resource collection."""


class ResourceStorageCollection:
    """Storage-backed Lovelace resource collection."""

    async def async_get_info(self) -> dict[str, int]: ...

    def async_items(self) -> list[dict[str, object]]: ...

    async def async_create_item(
        self, data: dict[str, object]
    ) -> dict[str, object]: ...

    async def async_update_item(
        self, item_id: str, updates: dict[str, object]
    ) -> dict[str, object]: ...
