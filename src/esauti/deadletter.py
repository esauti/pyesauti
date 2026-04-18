"""eSauti Python SDK — dead-letter sink for failed event envelopes."""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any


DeadLetterHook = Callable[[dict[str, Any], Exception], None]


class DeadLetterSink:
    """
    Writes failed event envelopes to a JSONL file.
    Override by supplying a custom hook callable.
    """

    def __init__(
        self,
        path: str | os.PathLike[str] = "deadletter/events.jsonl",
        hook: DeadLetterHook | None = None,
    ) -> None:
        self._path = Path(path)
        self._hook = hook

    def record(self, envelope: dict[str, Any], error: Exception) -> None:
        if self._hook is not None:
            self._hook(envelope, error)
        else:
            self._write(envelope, error)

    def _write(self, envelope: dict[str, Any], error: Exception) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "envelope": envelope,
            "error": str(error),
            "error_type": type(error).__name__,
        }
        with self._path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, default=str) + "\n")

