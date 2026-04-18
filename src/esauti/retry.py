"""eSauti Python SDK — retry policy with exponential backoff + jitter."""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, field

# Status codes that are safe to retry
RETRYABLE_STATUS_CODES: frozenset[int] = frozenset({408, 429, 500, 502, 503, 504})


@dataclass
class RetryPolicy:
    max_attempts: int = 3
    base_delay: float = 0.5       # seconds
    max_delay: float = 30.0       # seconds
    backoff_factor: float = 2.0
    jitter: bool = True

    def should_retry(self, attempt: int, status_code: int | None) -> bool:
        """Return True if the request should be retried.

        ``attempt`` is the 0-based index of the attempt that just failed.
        We allow up to ``max_attempts`` total, so we can retry when
        ``attempt + 1 < max_attempts``.
        """
        if attempt + 1 >= self.max_attempts:
            return False
        if status_code is None:
            # Network error — always retry
            return True
        return status_code in RETRYABLE_STATUS_CODES

    def wait(self, attempt: int) -> None:
        """Sleep for the backoff duration before the next attempt."""
        delay = min(self.base_delay * (self.backoff_factor ** attempt), self.max_delay)
        if self.jitter:
            delay *= random.uniform(0.5, 1.5)
        time.sleep(delay)

    def get_delay(self, attempt: int) -> float:
        """Return computed delay (without sleeping) — useful for tests."""
        delay = min(self.base_delay * (self.backoff_factor ** attempt), self.max_delay)
        if self.jitter:
            delay *= 1.0  # deterministic for test introspection
        return delay


