"""Bounded JSON response reading for external API requests."""
from __future__ import annotations

import json
from collections.abc import Coroutine, Mapping
from typing import Any, Protocol


class ResponseTooLargeError(ValueError):
    """The response body exceeds its configured maximum size."""


class InvalidJSONResponseError(ValueError):
    """The bounded response body is not valid JSON."""


class _ResponseContent(Protocol):
    """The streaming response content interface used by aiohttp."""

    def read(self, n: int) -> Coroutine[Any, Any, bytes]:
        """Read at most n bytes from the response body."""


class JSONResponse(Protocol):
    """The response fields required for bounded JSON decoding."""

    @property
    def headers(self) -> Mapping[str, str]:
        """Return the response headers."""

    @property
    def content(self) -> _ResponseContent:
        """Return the streaming response content."""


async def async_read_json_response(
    response: JSONResponse,
    *,
    max_bytes: int,
) -> object:
    """Read and decode a JSON response without buffering beyond max_bytes."""
    if max_bytes <= 0:
        raise ValueError("max_bytes must be positive")

    content_length = response.headers.get("Content-Length")
    if content_length is not None:
        try:
            declared_size = int(content_length)
        except ValueError:
            declared_size = None
        if declared_size is not None and declared_size > max_bytes:
            raise ResponseTooLargeError(
                f"Response exceeds the {max_bytes}-byte limit"
            )

    body = bytearray()
    while True:
        chunk = await response.content.read(
            min(64 * 1024, max_bytes + 1 - len(body))
        )
        if not chunk:
            break
        body.extend(chunk)
        if len(body) > max_bytes:
            raise ResponseTooLargeError(
                f"Response exceeds the {max_bytes}-byte limit"
            )

    try:
        return json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError) as err:
        raise InvalidJSONResponseError("Response is not valid JSON") from err
