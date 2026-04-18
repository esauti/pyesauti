"""eSauti Python SDK — authentication providers."""

from __future__ import annotations

import hashlib
import hmac
import time
from abc import ABC, abstractmethod
from typing import Any


class Auth(ABC):
    """Abstract auth provider."""

    @abstractmethod
    def sign(
        self,
        method: str,
        path: str,
        body: str,
        headers: dict[str, str],
    ) -> dict[str, str]:
        """Return additional/modified headers after signing."""
        ...


class BearerAuth(Auth):
    """Adds Authorization: Bearer <token>."""

    def __init__(self, token: str) -> None:
        self._token = token

    def sign(
        self,
        method: str,
        path: str,
        body: str,
        headers: dict[str, str],
    ) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._token}"}


class ApiKeyAuth(Auth):
    """Adds X-eSauti-Api-Key header (alternative to Bearer)."""

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def sign(
        self,
        method: str,
        path: str,
        body: str,
        headers: dict[str, str],
    ) -> dict[str, str]:
        return {"X-eSauti-Api-Key": self._api_key}


class HmacAuth(Auth):
    """
    HMAC-SHA256 signing for event injection.

    Signature base string:
        METHOD\\nPATH\\nTIMESTAMP\\nBODY_JSON
    """

    def __init__(self, secret: str) -> None:
        self._secret = secret.encode()

    def sign(
        self,
        method: str,
        path: str,
        body: str,
        headers: dict[str, str],
    ) -> dict[str, str]:
        timestamp = str(int(time.time()))
        base = "\n".join([method.upper(), path, timestamp, body])
        sig = hmac.new(self._secret, base.encode(), hashlib.sha256).hexdigest()
        return {
            "X-eSauti-Timestamp": timestamp,
            "X-eSauti-Signature": f"sha256={sig}",
        }

    @staticmethod
    def verify(
        secret: str,
        method: str,
        path: str,
        timestamp: str,
        body: str,
        signature: str,
    ) -> bool:
        """Verify an inbound HMAC signature (utility method)."""
        base = "\n".join([method.upper(), path, timestamp, body])
        expected = hmac.new(secret.encode(), base.encode(), hashlib.sha256).hexdigest()
        provided = signature.removeprefix("sha256=")
        return hmac.compare_digest(expected, provided)


class CompositeAuth(Auth):
    """Applies multiple auth providers in order."""

    def __init__(self, *providers: Auth) -> None:
        self._providers = providers

    def sign(
        self,
        method: str,
        path: str,
        body: str,
        headers: dict[str, str],
    ) -> dict[str, str]:
        result: dict[str, str] = {}
        for p in self._providers:
            result.update(p.sign(method, path, body, {**headers, **result}))
        return result

