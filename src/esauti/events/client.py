"""eSauti Python SDK — events injection client."""
from __future__ import annotations
import uuid
from typing import Any, Callable

from ..exceptions import ApiError, TransportError
from ..transport import HttpTransport
from ..deadletter import DeadLetterSink
from ..retry import RetryPolicy, RETRYABLE_STATUS_CODES
from .builder import build_envelope, validate_envelope
from .registry import get_registry


class EventsClient:
    """
    High-level events injection client.

    Usage::

        receipt = client.events.send(
            EventType.ORDER_CREATED,
            customer={"id": "cus_123"},
            data={"value": 99.0, "currency": "USD"},
        )
    """

    def __init__(
        self,
        transport: HttpTransport,
        *,
        base_url: str,
        events_endpoint: str = "/v1/inbound/event",
        source: str = "sdk",
        retry_policy: RetryPolicy | None = None,
        dead_letter: DeadLetterSink | None = None,
    ) -> None:
        self._transport = transport
        self._base_url = base_url.rstrip("/")
        self._endpoint = events_endpoint
        self._source = source
        self._retry = retry_policy or RetryPolicy()
        self._dead_letter = dead_letter or DeadLetterSink()

    def build(
        self,
        event_type,
        *,
        customer: dict[str, Any],
        entity: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        source: str | None = None,
        context: dict[str, Any] | None = None,
        consent: dict[str, Any] | None = None,
        occurred_at: str | None = None,
        event_id: str | None = None,
        external_event_id: str | None = None,
        esauti: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Build an event envelope without sending."""
        return build_envelope(
            event_type,
            customer=customer,
            entity=entity,
            data=data,
            source=source or self._source,
            context=context,
            consent=consent,
            occurred_at=occurred_at,
            event_id=event_id,
            external_event_id=external_event_id,
            esauti=esauti,
        )

    def send(
        self,
        event_type,
        *,
        customer: dict[str, Any] | None = None,
        entity: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        source: str | None = None,
        context: dict[str, Any] | None = None,
        consent: dict[str, Any] | None = None,
        occurred_at: str | None = None,
        event_id: str | None = None,
        external_event_id: str | None = None,
        esauti: dict[str, Any] | None = None,
        envelope: dict[str, Any] | None = None,
        idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        """
        Build (or accept a pre-built) envelope, validate, then POST to eSauti.

        ``customer`` identifies *who* triggered the event.
        ``entity``   identifies *what* was affected (order, product, ticket…).
        When ``entity`` is omitted it defaults to the resource portion of
        ``event_type`` + ``customer["id"]``.
        ``esauti``   optional eSauti tracking context:
                     ``{"id": "123", "device_id": "abc"}``
        """
        if envelope is None:
            if customer is None:
                raise ValueError("customer is required when envelope is not provided")
            envelope = self.build(
                event_type,
                customer=customer,
                entity=entity,
                data=data,
                source=source,
                context=context,
                consent=consent,
                occurred_at=occurred_at,
                event_id=event_id,
                external_event_id=external_event_id,
                esauti=esauti,
            )

        validate_envelope(envelope)

        ikey = idempotency_key or str(uuid.uuid4())
        url = self._base_url + self._endpoint
        headers = {
            "Content-Type": "application/json",
            "X-eSauti-Source": source or self._source,
            "Idempotency-Key": ikey,
        }

        attempt = 0
        last_error: Exception | None = None
        while True:
            if attempt > 0:
                self._retry.wait(attempt - 1)
            try:
                resp = self._transport.request(
                    "POST",
                    url,
                    headers=headers,
                    json_body=envelope,
                )
                return resp.body if isinstance(resp.body, dict) else {"raw": resp.body}
            except (ApiError, TransportError) as exc:
                last_error = exc
                status = exc.status_code if isinstance(exc, ApiError) else None
                if not self._retry.should_retry(attempt, status):
                    self._dead_letter.record(envelope, exc)
                    raise
                attempt += 1
