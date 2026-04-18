"""eSauti Python SDK — HTTP transport abstraction."""

from __future__ import annotations

import json
import logging
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .auth import Auth
from .exceptions import ApiError, TransportError
from .retry import RetryPolicy, RETRYABLE_STATUS_CODES


@dataclass
class Response:
    status_code: int
    headers: dict[str, str]
    body: Any  # parsed JSON or raw text


class HttpTransport(ABC):
    """Abstract HTTP transport interface."""

    @abstractmethod
    def request(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        params: dict[str, Any] | None = None,
        json_body: Any = None,
    ) -> Response:
        ...


class RequestsTransport(HttpTransport):
    """
    Default requests-backed transport.

    Features:
    - Configurable timeout and TLS
    - Auth header injection via Auth provider
    - X-Request-Id middleware
    - Debug request/response logging
    - Retry via RetryPolicy
    """

    def __init__(
        self,
        auth: Auth | None = None,
        timeout: float = 30.0,
        retry_policy: RetryPolicy | None = None,
        logger: logging.Logger | None = None,
        debug: bool = False,
    ) -> None:
        self._auth = auth
        self._timeout = timeout
        self._retry = retry_policy or RetryPolicy()
        self._logger = logger or logging.getLogger("esauti.transport")
        self._debug = debug
        self._session = self._build_session()

    def _build_session(self) -> requests.Session:
        session = requests.Session()
        # urllib3 retry for connection errors only; logic retries handle status codes
        adapter = HTTPAdapter(
            max_retries=Retry(total=0, raise_on_status=False)
        )
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        return session

    def request(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        params: dict[str, Any] | None = None,
        json_body: Any = None,
    ) -> Response:
        headers = dict(headers or {})
        headers.setdefault("X-Request-Id", str(uuid.uuid4()))
        headers.setdefault("Content-Type", "application/json")

        body_str = json.dumps(json_body, default=str) if json_body is not None else ""

        # Parse path from full URL for auth signing
        from urllib.parse import urlparse
        parsed = urlparse(url)
        path = parsed.path or "/"

        if self._auth:
            auth_headers = self._auth.sign(method.upper(), path, body_str, headers)
            headers.update(auth_headers)

        attempt = 0
        last_exc: Exception | None = None
        last_status: int | None = None

        while True:
            if attempt > 0:
                self._retry.wait(attempt - 1)

            try:
                if self._debug:
                    self._logger.debug(
                        "→ %s %s headers=%s body=%s",
                        method.upper(), url,
                        {k: ("[REDACTED]" if k.lower() in ("authorization", "x-esauti-signature") else v)
                         for k, v in headers.items()},
                        body_str[:500] if body_str else "",
                    )

                resp = self._session.request(
                    method=method.upper(),
                    url=url,
                    headers=headers,
                    params=params,
                    data=body_str.encode() if body_str else None,
                    timeout=self._timeout,
                    verify=False,
                )
                last_status = resp.status_code

                if self._debug:
                    self._logger.debug("← %s body=%s", resp.status_code, resp.text[:500])

                if resp.status_code >= 200 and resp.status_code < 300:
                    try:
                        body = resp.json()
                    except ValueError:
                        body = resp.text
                    return Response(
                        status_code=resp.status_code,
                        headers=dict(resp.headers),
                        body=body,
                    )

                # Non-2xx
                if not self._retry.should_retry(attempt, resp.status_code):
                    try:
                        body = resp.json()
                    except ValueError:
                        body = resp.text
                    raise ApiError(
                        status_code=resp.status_code,
                        body=body,
                        headers=dict(resp.headers),
                        message=f"HTTP {resp.status_code}: {url}",
                    )

                attempt += 1

            except (requests.ConnectionError, requests.Timeout) as exc:
                last_exc = exc
                if not self._retry.should_retry(attempt, None):
                    raise TransportError(f"Network error after {attempt} attempts: {exc}") from exc
                attempt += 1

    def close(self) -> None:
        self._session.close()

    def __enter__(self) -> "RequestsTransport":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

