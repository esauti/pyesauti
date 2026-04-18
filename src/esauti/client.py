"""eSauti Python SDK — EsautiClient unified entrypoint."""
from __future__ import annotations
from typing import Any, Callable

from .auth import BearerAuth, HmacAuth, CompositeAuth, Auth
from .transport import RequestsTransport
from .retry import RetryPolicy
from .deadletter import DeadLetterSink, DeadLetterHook
from ._logging import get_logger
from .api import ApiClient
from .events.client import EventsClient


class EsautiClient:
    """
    Unified eSauti SDK client.

    Parameters
    ----------
    base_url : str
        Base URL of the eSauti / Mautic instance, e.g. ``https://mautic.example.com/api``
    token : str, optional
        Bearer token for Authorization header.
    hmac_secret : str, optional
        HMAC secret for event signing.
    api_key : str, optional
        API key (alternative to Bearer).
    timeout : float
        HTTP request timeout in seconds (default 30).
    max_retries : int
        Maximum retry attempts (default 3).
    debug : bool
        Enable verbose request/response logging.
    redact_pii : bool
        Redact email and phone numbers from logs.
    events_endpoint : str
        Override the events injection path.
    source : str
        X-eSauti-Source header value (default "sdk").
    dead_letter_path : str
        Path to dead-letter JSONL file.
    dead_letter_hook : callable, optional
        Custom dead-letter callback ``(envelope, error) -> None``.
    """

    def __init__(
        self,
        base_url: str,
        *,
        token: str | None = None,
        hmac_secret: str | None = None,
        api_key: str | None = None,
        timeout: float = 30.0,
        max_retries: int = 3,
        debug: bool = False,
        redact_pii: bool = False,
        events_endpoint: str = "/v1/inbound/event",
        source: str = "sdk",
        dead_letter_path: str = "deadletter/events.jsonl",
        dead_letter_hook: DeadLetterHook | None = None,
        transport: Any | None = None,  # injectable for tests
    ) -> None:
        self._logger = get_logger(debug=debug, redact_pii=redact_pii)

        # Build auth
        auth_providers = []
        if token:
            auth_providers.append(BearerAuth(token))
        elif api_key:
            from .auth import ApiKeyAuth
            auth_providers.append(ApiKeyAuth(api_key))

        # HMAC is applied on the events transport only
        event_auth_providers = list(auth_providers)
        if hmac_secret:
            event_auth_providers.append(HmacAuth(hmac_secret))

        retry = RetryPolicy(max_attempts=max_retries)
        dead_letter = DeadLetterSink(
            path=dead_letter_path,
            hook=dead_letter_hook,
        )

        api_auth = CompositeAuth(*auth_providers) if auth_providers else None
        event_auth = CompositeAuth(*event_auth_providers) if event_auth_providers else None

        if transport is not None:
            # Use injected transport for both modules (test override)
            self._api_transport = transport
            self._event_transport = transport
        else:
            self._api_transport = RequestsTransport(
                auth=api_auth,
                timeout=timeout,
                retry_policy=retry,
                logger=self._logger,
                debug=debug,
            )
            self._event_transport = RequestsTransport(
                auth=event_auth,
                timeout=timeout,
                retry_policy=retry,
                logger=self._logger,
                debug=debug,
            )

        self.api = ApiClient(self._api_transport, base_url)
        self.events = EventsClient(
            self._event_transport,
            base_url=base_url,
            events_endpoint=events_endpoint,
            source=source,
            retry_policy=retry,
            dead_letter=dead_letter,
        )

    def close(self) -> None:
        for t in (self._api_transport, self._event_transport):
            if hasattr(t, "close"):
                t.close()

    def __enter__(self) -> "EsautiClient":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
