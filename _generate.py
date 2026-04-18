#!/usr/bin/env python3
"""Generator script — writes all eSauti SDK source files."""
import pathlib, os

BASE = pathlib.Path(__file__).parent

def w(rel, content):
    p = BASE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    print(f"  wrote {rel}")

# ── src/esauti/__init__.py ──────────────────────────────────────────────────
w("src/esauti/__init__.py", """\
\"\"\"eSauti Python SDK.\"\"\"
from .client import EsautiClient
from .exceptions import ApiError, EventValidationError, TransportError, EsautiError
from .auth import BearerAuth, ApiKeyAuth, HmacAuth, CompositeAuth
from .events import EventType

__all__ = [
    "EsautiClient",
    "ApiError",
    "EventValidationError",
    "TransportError",
    "EsautiError",
    "BearerAuth",
    "ApiKeyAuth",
    "HmacAuth",
    "CompositeAuth",
    "EventType",
]
__version__ = "0.1.0"
""")

# ── src/esauti/events/__init__.py ───────────────────────────────────────────
w("src/esauti/events/__init__.py", """\
\"\"\"eSauti events module.\"\"\"
from .registry import get_registry, get_event_type_enum, reload_registry, EventDefinition
from .builder import build_envelope, validate_envelope
from .client import EventsClient

# Lazy EventType enum proxy — resolved at first attribute access
import sys
from types import ModuleType


class _EventTypeModule(ModuleType):
    _enum = None

    def __getattr__(self, name):
        if self._enum is None:
            self._enum = get_event_type_enum()
        try:
            return self._enum[name]
        except KeyError:
            raise AttributeError(name)

    @property
    def EventType(self):
        if self._enum is None:
            self._enum = get_event_type_enum()
        return self._enum


_mod = _EventTypeModule(__name__)
_mod.__dict__.update({k: v for k, v in globals().items() if not k.startswith("_")})
sys.modules[__name__] = _mod

# Direct import: from esauti.events import EventType
def __getattr__(name):
    if name == "EventType":
        return get_event_type_enum()
    raise AttributeError(name)

EventType = get_event_type_enum()

__all__ = ["EventType", "EventsClient", "EventDefinition", "get_registry",
           "reload_registry", "build_envelope", "validate_envelope"]
""")

# ── src/esauti/events/registry.py ──────────────────────────────────────────
w("src/esauti/events/registry.py", """\
\"\"\"eSauti Python SDK — event type registry loader.\"\"\"
from __future__ import annotations
import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


@dataclass(frozen=True)
class EventDefinition:
    id: str
    group_id: str
    status: str
    name_en: str
    description_en: str
    required_properties: list
    recommended_properties: list
    entity_type: object  # str | None


def _load_registry(path=None):
    if path is None:
        candidates = [
            Path(__file__).parents[4] / "registry.json",
            Path(__file__).parents[3] / "registry.json",
            Path(__file__).parent / "registry.json",
        ]
        for c in candidates:
            if c.exists():
                path = c
                break
        else:
            return {}
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    result = {}
    for ev in raw.get("events", []):
        ev_id = ev["id"]
        name_info = ev.get("name", {})
        desc_info = ev.get("description", {})
        result[ev_id] = EventDefinition(
            id=ev_id,
            group_id=ev.get("group_id", ""),
            status=ev.get("status", "active"),
            name_en=name_info.get("en", ev_id) if isinstance(name_info, dict) else str(name_info),
            description_en=desc_info.get("en", "") if isinstance(desc_info, dict) else str(desc_info),
            required_properties=ev.get("required_properties", []),
            recommended_properties=ev.get("recommended_properties", []),
            entity_type=ev.get("entity_type"),
        )
    return result


_REGISTRY = None


def get_registry(path=None):
    global _REGISTRY
    if _REGISTRY is None:
        _REGISTRY = _load_registry(path)
    return _REGISTRY


def reload_registry(path):
    global _REGISTRY
    _REGISTRY = _load_registry(path)
    return _REGISTRY


def _make_enum_name(event_id):
    return event_id.upper().replace(".", "_").replace("-", "_")


def build_event_type_enum():
    registry = get_registry()
    members = {_make_enum_name(k): k for k in registry}
    members["CUSTOM"] = "custom"
    return Enum("EventType", members)


_EventTypeEnum = None


def get_event_type_enum():
    global _EventTypeEnum
    if _EventTypeEnum is None:
        _EventTypeEnum = build_event_type_enum()
    return _EventTypeEnum
""")

# ── src/esauti/events/builder.py ───────────────────────────────────────────
w("src/esauti/events/builder.py", """\
\"\"\"eSauti Python SDK — event envelope builder + validator.\"\"\"
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Any

from ..exceptions import EventValidationError
from .registry import get_registry


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _resolve_event_type(event_type) -> str:
    \"\"\"Accept enum member, string, or value.\"\"\"
    if hasattr(event_type, "value"):
        return str(event_type.value)
    return str(event_type)


def build_envelope(
    event_type,
    *,
    identity: dict[str, Any],
    data: dict[str, Any] | None = None,
    source: str = "sdk",
    context: dict[str, Any] | None = None,
    consent: dict[str, Any] | None = None,
    occurred_at: str | None = None,
    event_id: str | None = None,
    external_event_id: str | None = None,
) -> dict[str, Any]:
    \"\"\"
    Build a canonical eSauti event envelope.

    Parameters
    ----------
    event_type: EventType enum member or plain string, e.g. \"customer.created\"
    identity:   customer identity dict, e.g. {\"id\": \"cus_123\", \"email\": \"...\"}
    data:       event properties dict
    source:     source system name
    context:    optional context dict
    consent:    optional consent dict
    occurred_at: ISO-8601 timestamp (defaults to now)
    event_id:   optional stable event id (UUID)
    external_event_id: provider-specific event id
    \"\"\"
    et = _resolve_event_type(event_type)
    envelope: dict[str, Any] = {
        "id": event_id or str(uuid.uuid4()),
        "type": et,
        "occurred_at": occurred_at or _now_iso(),
        "source": source,
        "customer": identity,
        "entity": {
            "type": identity.get("type", et.split(".")[0] if "." in et else et),
            "id": identity.get("id", ""),
        },
        "properties": data or {},
    }
    if external_event_id:
        envelope["external_event_id"] = external_event_id
    if context:
        envelope["context"] = context
    if consent:
        envelope["consent"] = consent
    return envelope


def validate_envelope(envelope: dict[str, Any]) -> None:
    \"\"\"Raise EventValidationError if required fields are missing.\"\"\"
    et = envelope.get("type", "")
    registry = get_registry()
    defn = registry.get(et)
    if defn is None:
        return  # unknown event type — allow pass-through

    missing: list[str] = []
    for req in defn.required_properties:
        # Support dot-path like \"customer.id\"
        parts = req.split(".")
        if len(parts) == 1:
            if not envelope.get(req):
                missing.append(req)
        elif len(parts) == 2:
            parent, child = parts
            sub = envelope.get(parent)
            if not isinstance(sub, dict) or not sub.get(child):
                missing.append(req)

    if missing:
        raise EventValidationError(et, missing)
""")

# ── src/esauti/events/client.py ────────────────────────────────────────────
w("src/esauti/events/client.py", """\
\"\"\"eSauti Python SDK — events injection client.\"\"\"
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
    \"\"\"
    High-level events injection client.

    Usage::

        receipt = client.events.send(
            EventType.ORDER_CREATED,
            identity={\"id\": \"cus_123\"},
            data={\"value\": 99.0, \"currency\": \"USD\"},
        )
    \"\"\"

    def __init__(
        self,
        transport: HttpTransport,
        *,
        base_url: str,
        events_endpoint: str = "/api/integrations/events",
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
        identity: dict[str, Any],
        data: dict[str, Any] | None = None,
        source: str | None = None,
        context: dict[str, Any] | None = None,
        consent: dict[str, Any] | None = None,
        occurred_at: str | None = None,
        event_id: str | None = None,
        external_event_id: str | None = None,
    ) -> dict[str, Any]:
        \"\"\"Build an event envelope without sending.\"\"\"
        return build_envelope(
            event_type,
            identity=identity,
            data=data,
            source=source or self._source,
            context=context,
            consent=consent,
            occurred_at=occurred_at,
            event_id=event_id,
            external_event_id=external_event_id,
        )

    def send(
        self,
        event_type,
        *,
        identity: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        source: str | None = None,
        context: dict[str, Any] | None = None,
        consent: dict[str, Any] | None = None,
        occurred_at: str | None = None,
        event_id: str | None = None,
        external_event_id: str | None = None,
        envelope: dict[str, Any] | None = None,
        idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        \"\"\"
        Build (or accept pre-built) envelope, validate, then POST to eSauti.
        Retries on transient failures; writes to dead-letter on permanent failure.
        \"\"\"
        if envelope is None:
            if identity is None:
                raise ValueError("identity is required when envelope is not provided")
            envelope = self.build(
                event_type,
                identity=identity,
                data=data,
                source=source,
                context=context,
                consent=consent,
                occurred_at=occurred_at,
                event_id=event_id,
                external_event_id=external_event_id,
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
""")

# ── src/esauti/api/__init__.py ──────────────────────────────────────────────
w("src/esauti/api/__init__.py", """\
\"\"\"eSauti REST API module.\"\"\"
from .client import ApiClient

__all__ = ["ApiClient"]
""")

# ── src/esauti/api/client.py ────────────────────────────────────────────────
w("src/esauti/api/client.py", """\
\"\"\"eSauti Python SDK — OpenAPI-backed REST API client.\"\"\"
from __future__ import annotations
from typing import Any

from ..exceptions import ApiError
from ..transport import HttpTransport


class _Resource:
    def __init__(self, client: \"ApiClient\", resource: str) -> None:
        self._client = client
        self._resource = resource

    def _url(self, *parts: str) -> str:
        segs = [self._client._base_url.rstrip(\"/\"), self._resource]
        segs.extend(str(p) for p in parts)
        return \"/\".join(segs)

    def list(self, **params: Any) -> dict[str, Any]:
        \"\"\"GET /{resource}\"\"\"
        return self._client._get(self._url(), params=params or None)

    def get(self, resource_id: int | str, **params: Any) -> dict[str, Any]:
        \"\"\"GET /{resource}/{id}\"\"\"
        return self._client._get(self._url(str(resource_id)), params=params or None)

    def create(self, body: dict[str, Any]) -> dict[str, Any]:
        \"\"\"POST /{resource}/new\"\"\"
        return self._client._post(self._url(\"new\"), body)

    def update(self, resource_id: int | str, body: dict[str, Any], method: str = \"PATCH\") -> dict[str, Any]:
        \"\"\"PATCH /{resource}/{id}/edit\"\"\"
        return self._client._request(method, self._url(str(resource_id), \"edit\"), body=body)

    def delete(self, resource_id: int | str) -> dict[str, Any]:
        \"\"\"DELETE /{resource}/{id}/delete\"\"\"
        return self._client._delete(self._url(str(resource_id), \"delete\"))


class ContactsResource(_Resource):
    def __init__(self, client: \"ApiClient\") -> None:
        super().__init__(client, \"contacts\")

    def add_utm(self, contact_id: int | str, body: dict[str, Any]) -> dict[str, Any]:
        return self._client._post(self._url(str(contact_id), \"utm\", \"add\"), body)

    def remove_utm(self, contact_id: int | str, utm_id: int | str) -> dict[str, Any]:
        return self._client._request(\"DELETE\", self._url(str(contact_id), \"utm\", str(utm_id), \"remove\"))

    def segments(self, contact_id: int | str) -> dict[str, Any]:
        return self._client._get(self._url(str(contact_id), \"segments\"))

    def campaigns(self, contact_id: int | str) -> dict[str, Any]:
        return self._client._get(self._url(str(contact_id), \"campaigns\"))

    def notes(self, contact_id: int | str) -> dict[str, Any]:
        return self._client._get(self._url(str(contact_id), \"notes\"))

    def dnc(self, contact_id: int | str, channel: str, reason: int = 3, comments: str = \"\") -> dict[str, Any]:
        return self._client._post(
            self._url(str(contact_id), \"dnc\", channel, \"add\"),
            {\"reason\": reason, \"comments\": comments},
        )


class FieldsResource(_Resource):
    \"\"\"Contact Fields (/fields/contact) and Company Fields (/fields/company).\"\"\"

    def __init__(self, client: \"ApiClient\", object_type: str = \"contact\") -> None:
        super().__init__(client, f\"fields/{object_type}\")


class ApiClient:
    \"\"\"
    Unified REST API client backed by the OpenAPI spec.

    Exposes typed resource sub-clients:
        client.api.contacts
        client.api.campaigns
        client.api.categories
        client.api.assets
        client.api.forms
        client.api.notifications
        client.api.point_groups
        client.api.reports
        client.api.sms
        client.api.fields          (contact fields)
        client.api.company_fields  (company fields)
    \"\"\"

    def __init__(self, transport: HttpTransport, base_url: str) -> None:
        self._transport = transport
        self._base_url = base_url.rstrip(\"/\")

        # Resource sub-clients
        self.contacts = ContactsResource(self)
        self.campaigns = _Resource(self, \"campaigns\")
        self.categories = _Resource(self, \"categories\")
        self.assets = _Resource(self, \"assets\")
        self.forms = _Resource(self, \"forms\")
        self.notifications = _Resource(self, \"notifications\")
        self.point_groups = _Resource(self, \"pointgroups\")
        self.reports = _Resource(self, \"reports\")
        self.sms = _Resource(self, \"smses\")
        self.fields = FieldsResource(self, \"contact\")
        self.company_fields = FieldsResource(self, \"company\")

    # ── low-level helpers ────────────────────────────────────────────────
    def _request(
        self,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        resp = self._transport.request(
            method,
            url,
            headers={\"Accept\": \"application/json\"},
            params=params,
            json_body=body,
        )
        return resp.body

    def _get(self, url: str, params=None) -> dict[str, Any]:
        return self._request(\"GET\", url, params=params)

    def _post(self, url: str, body: dict[str, Any]) -> dict[str, Any]:
        return self._request(\"POST\", url, body=body)

    def _delete(self, url: str) -> dict[str, Any]:
        return self._request(\"DELETE\", url)

    def call(self, method: str, path: str, *, params=None, body=None) -> dict[str, Any]:
        \"\"\"Generic low-level call for any endpoint.\"\"\"
        url = self._base_url + \"/\" + path.lstrip(\"/\")
        return self._request(method, url, params=params, body=body)
""")

# ── src/esauti/client.py ────────────────────────────────────────────────────
w("src/esauti/client.py", """\
\"\"\"eSauti Python SDK — EsautiClient unified entrypoint.\"\"\"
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
    \"\"\"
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
        X-eSauti-Source header value (default \"sdk\").
    dead_letter_path : str
        Path to dead-letter JSONL file.
    dead_letter_hook : callable, optional
        Custom dead-letter callback ``(envelope, error) -> None``.
    \"\"\"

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
        events_endpoint: str = \"/api/integrations/events\",
        source: str = \"sdk\",
        dead_letter_path: str = \"deadletter/events.jsonl\",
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
            if hasattr(t, \"close\"):
                t.close()

    def __enter__(self) -> \"EsautiClient\":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
""")

print("All source files written.")

