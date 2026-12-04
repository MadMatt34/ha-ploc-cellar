"""Precise typing overlay for Home Assistant selector classes.

Home Assistant's selector registry currently erases the concrete generic
configuration type on registered selector classes. Keep the public runtime
API unchanged while exposing the concrete types used by this integration.
"""
from collections.abc import Mapping, Sequence
from enum import StrEnum
from typing import Any, Literal, Required, TypedDict


class BaseSelectorConfig(TypedDict, total=False):
    """Common selector configuration."""


class Selector[_ConfigT: Mapping[str, Any]]:
    """Base class for Home Assistant selectors."""

    CONFIG_SCHEMA: Any
    config: _ConfigT
    selector_type: str

    def __init__(self, config: _ConfigT | None = None) -> None: ...


class NumberSelectorConfig(BaseSelectorConfig, total=False):
    """Configuration for a number selector."""

    min: float
    max: float
    step: float | Literal["any"]
    unit_of_measurement: str
    mode: NumberSelectorMode
    translation_key: str


class NumberSelectorMode(StrEnum):
    """Available number selector modes."""

    BOX = "box"
    SLIDER = "slider"


class NumberSelector(Selector[NumberSelectorConfig]):
    """Selector of a numeric value."""

    def __init__(self, config: NumberSelectorConfig | None = None) -> None: ...

    def __call__(self, data: Any) -> float: ...


class TextSelectorType(StrEnum):
    """Available text selector input types."""

    COLOR = "color"
    DATE = "date"
    DATETIME_LOCAL = "datetime-local"
    EMAIL = "email"
    MONTH = "month"
    NUMBER = "number"
    PASSWORD = "password"
    SEARCH = "search"
    TEL = "tel"
    TEXT = "text"
    TIME = "time"
    URL = "url"
    WEEK = "week"


class TextSelectorConfig(BaseSelectorConfig, total=False):
    """Configuration for a text selector."""

    multiline: bool
    prefix: str
    suffix: str
    type: TextSelectorType
    autocomplete: str
    multiple: bool


class TextSelector(Selector[TextSelectorConfig]):
    """Selector for text input."""

    def __init__(self, config: TextSelectorConfig | None = None) -> None: ...

    def __call__(self, data: Any) -> str | list[str]: ...


class SelectOptionDict(TypedDict):
    """An option in a select selector."""

    value: str
    label: str


class SelectSelectorMode(StrEnum):
    """Available select selector modes."""

    LIST = "list"
    DROPDOWN = "dropdown"


class SelectSelectorConfig(BaseSelectorConfig, total=False):
    """Configuration for a select selector."""

    options: Required[Sequence[SelectOptionDict] | Sequence[str]]
    multiple: bool
    custom_value: bool
    mode: SelectSelectorMode
    translation_key: str
    sort: bool


class SelectSelector(Selector[SelectSelectorConfig]):
    """Selector for a single-choice input."""

    def __init__(self, config: SelectSelectorConfig) -> None: ...

    def __call__(self, data: Any) -> str | list[str]: ...
