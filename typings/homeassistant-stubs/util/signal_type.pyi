"""Typing overlay matching Home Assistant's SignalType stub."""

from typing import override


class _SignalTypeBase[*_Ts]:
    """Generic signal name used by Home Assistant's dispatcher."""

    def __init__(self, value: str, /) -> None: ...

    @override
    def __hash__(self) -> int: ...

    @override
    def __eq__(self, other: object, /) -> bool: ...


class SignalType[*_Ts](_SignalTypeBase[*_Ts]):
    """Generic string type for dispatcher signals."""


class SignalTypeFormat[*_Ts](_SignalTypeBase[*_Ts]):
    """Generic string type requiring formatting before dispatch."""

    def format(self, *args: object, **kwargs: object) -> SignalType[*_Ts]: ...
