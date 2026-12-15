"""Typing overlay for Home Assistant's typed data dictionary keys."""

from typing import Any, Generic, TypeVar, overload

_T = TypeVar("_T")


class _Key(Generic[_T]):
    """Base type for keys carrying a value type."""

    def __init__(self, value: str, /) -> None: ...


class HassEntryKey(_Key[_T]):
    """Key type for config-entry data."""


class HassKey(_Key[_T]):
    """Key type for Home Assistant data."""


class HassDict(dict[_Key[Any] | str, Any]):
    """Dictionary with typed lookup for HassKey instances."""

    @overload
    def __getitem__[_S](self, key: HassEntryKey[_S], /) -> dict[str, _S]: ...

    @overload
    def __getitem__[_S](self, key: HassKey[_S], /) -> _S: ...

    @overload
    def __getitem__(self, key: str, /) -> Any: ...
