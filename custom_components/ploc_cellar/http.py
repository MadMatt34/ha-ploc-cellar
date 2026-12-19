"""Bounded JSON response reading for external API requests."""
from __future__ import annotations

import json
from collections.abc import AsyncIterator, Mapping
from typing import Protocol


class ResponseTooLargeError(ValueError):
    """The response body exceeds its configured maximum size."""


class InvalidJSONResponseError(ValueError):
    """The bounded response body is not valid JSON."""


class _ResponseContent(Protocol):
    """The streaming response content interface used by aiohttp."""

    def iter_chunked(self, n: int) -> AsyncIterator[bytes]:
        """Yield response body chunks no larger than n bytes."""


class JSONResponse(Protocol):
    """The response fields required for bounded JSON decoding."""

    headers: Mapping[str, str]
    content: _ResponseContent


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

    chunks: list[bytes] = []
    total_size = 0
    async for chunk in response.content.iter_chunked(64 * 1024):
        total_size += len(chunk)
        if total_size > max_bytes:
            raise ResponseTooLargeError(
                f"Response exceeds the {max_bytes}-byte limit"
            )
        chunks.append(chunk)

    try:
        return json.loads(b"".join(chunks))
    except (json.JSONDecodeError, UnicodeDecodeError) as err:
        raise InvalidJSONResponseError("Response is not valid JSON") from err
