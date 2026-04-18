"""eSauti Python SDK — exceptions."""

from __future__ import annotations

from typing import Any


class EsautiError(Exception):
    """Base class for all eSauti SDK errors."""


class ApiError(EsautiError):
    """Raised when the server returns a non-2xx response."""

    def __init__(
        self,
        status_code: int,
        body: Any,
        headers: dict[str, str] | None = None,
        message: str | None = None,
    ) -> None:
        self.status_code = status_code
        self.body = body
        self.headers = headers or {}
        self.message = message or f"HTTP {status_code}"
        super().__init__(self.message)

    def __repr__(self) -> str:
        return f"ApiError(status_code={self.status_code!r}, message={self.message!r})"


class EventValidationError(EsautiError):
    """Raised when an event payload is missing required fields."""

    def __init__(self, event_type: str, missing: list[str]) -> None:
        self.event_type = event_type
        self.missing = missing
        super().__init__(
            f"Event '{event_type}' is missing required fields: {missing}"
        )


class TransportError(EsautiError):
    """Raised on network-level failures (connection refused, timeout, etc.)."""

