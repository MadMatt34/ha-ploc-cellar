"""Tests for bounded HTTP JSON response reading."""
from __future__ import annotations

import asyncio

import pytest
from ploc_cellar.http import (
    InvalidJSONResponseError,
    ResponseTooLargeError,
    async_read_json_response,
)


class _Content:
    """Small streaming response body used by the bounded-reader tests."""

    def __init__(self, body: bytes) -> None:
        self.body = body
        self.bytes_yielded = 0

    async def read(self, n: int) -> bytes:
        chunk = self.body[self.bytes_yielded : self.bytes_yielded + n]
        self.bytes_yielded += len(chunk)
        return chunk


class _Response:
    """Minimal response implementing the bounded reader's protocol."""

    def __init__(self, body: bytes, content_length: str | None = None) -> None:
        self.headers = (
            {"Content-Length": content_length} if content_length is not None else {}
        )
        self.content = _Content(body)


def test_json_response_accepts_body_at_exact_limit() -> None:
    """A valid JSON response whose body equals the limit is accepted."""
    response = _Response(b'{"ok":true}')

    result = asyncio.run(async_read_json_response(response.content, max_bytes=11))

    assert result == {"ok": True}
    assert response.content.bytes_yielded == 11


def test_json_response_rejects_declared_oversized_body_before_reading() -> None:
    """A trustworthy oversized Content-Length is rejected without buffering."""
    response = _Response(b'{"ok":true}', content_length="100")

    with pytest.raises(ResponseTooLargeError):
        asyncio.run(async_read_json_response(
            response.content,
            max_bytes=11,
            content_length=response.headers.get("Content-Length"),
        ))

    assert response.content.bytes_yielded == 0


def test_json_response_rejects_streamed_body_without_content_length() -> None:
    """The streaming limit also applies when Content-Length is absent."""
    body = b'{"value":"' + b"x" * 100 + b'"}'
    response = _Response(body)

    with pytest.raises(ResponseTooLargeError):
        asyncio.run(async_read_json_response(
            response.content,
            max_bytes=32,
            content_length=response.headers.get("Content-Length"),
        ))

    assert response.content.bytes_yielded == 33


def test_json_response_rejects_invalid_json() -> None:
    """Invalid JSON is distinguished from a response that exceeds its limit."""
    response = _Response(b"{invalid}")

    with pytest.raises(InvalidJSONResponseError):
        asyncio.run(async_read_json_response(response.content, max_bytes=32))


def test_json_response_requires_positive_limit() -> None:
    """A non-positive response limit is rejected as a programming error."""
    response = _Response(b"{}")

    with pytest.raises(ValueError, match="positive"):
        asyncio.run(async_read_json_response(response.content, max_bytes=0))
