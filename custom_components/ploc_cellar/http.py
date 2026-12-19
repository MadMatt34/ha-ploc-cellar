"""Bounded JSON response reading for external API requests."""
from __future__ import annotations

import json
from typing import Protocol


class ResponseTooLargeError(ValueError):
    """The response body exceeds its configured maximum size."""


class InvalidJSONResponseError(ValueError):
    """The bounded response body is not valid JSON."""


class _ResponseContent(Protocol):
    """The streaming response content interface used by aiohttp."""

    async def read(self, n: int = -1) -> bytes:
        """Read at most n bytes from the response body."""
        ...


async def async_read_json_response(
    content: _ResponseContent,
    *,
    max_bytes: int,
    content_length: str | None = None,
) -> object:
    """Read and decode a JSON response without buffering beyond max_bytes."""
    if max_bytes <= 0:
        raise ValueError("max_bytes must be positive")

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
        chunk = await content.read(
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
