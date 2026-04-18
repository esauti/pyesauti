"""eSauti Python SDK — structured logging with redaction."""

from __future__ import annotations

import logging
import re
from typing import Any

_REDACT_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(Bearer\s+)\S+", re.IGNORECASE),
    re.compile(r"(sha256=)\S+", re.IGNORECASE),
    re.compile(r"(X-eSauti-Signature:\s*)\S+", re.IGNORECASE),
]

_PII_PATTERNS: list[re.Pattern[str]] = [
    # email
    re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"),
    # phone (E.164 style)
    re.compile(r"\+?[1-9]\d{7,14}"),
]


def _redact(value: str, redact_pii: bool = False) -> str:
    for pat in _REDACT_PATTERNS:
        value = pat.sub(lambda m: m.group(1) + "[REDACTED]", value)
    if redact_pii:
        for pat in _PII_PATTERNS:
            value = pat.sub("[PII]", value)
    return value


class RedactingFormatter(logging.Formatter):
    def __init__(self, *args: Any, redact_pii: bool = False, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._redact_pii = redact_pii

    def format(self, record: logging.LogRecord) -> str:
        formatted = super().format(record)
        return _redact(formatted, self._redact_pii)


def get_logger(name: str = "esauti", debug: bool = False, redact_pii: bool = False) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            RedactingFormatter(
                fmt="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
                redact_pii=redact_pii,
            )
        )
        logger.addHandler(handler)
    logger.setLevel(logging.DEBUG if debug else logging.WARNING)
    return logger

