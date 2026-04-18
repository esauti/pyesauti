"""eSauti Python SDK — event envelope builder + validator."""
from __future__ import annotations
import random
import time
from datetime import datetime, timezone
from typing import Any

from ..exceptions import EventValidationError
from .registry import get_registry


def _generate_event_id() -> str:
    """Generate a sortable, human-readable event ID: evt_<unix_ts>_<5-digit random>."""
    return f"evt_{int(time.time())}_{random.randint(10000, 99999)}"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _resolve_event_type(event_type) -> str:
    """Accept enum member, string, or value."""
    if hasattr(event_type, "value"):
        return str(event_type.value)
    return str(event_type)


def build_envelope(
    event_type,
    *,
    customer: dict[str, Any],
    entity: dict[str, Any] | None = None,
    data: dict[str, Any] | None = None,
    source: str = "sdk",
    context: dict[str, Any] | None = None,
    consent: dict[str, Any] | None = None,
    occurred_at: str | None = None,
    event_id: str | None = None,
    external_event_id: str | None = None,
) -> dict[str, Any]:
    """
    Build a canonical eSauti event envelope.

    Parameters
    ----------
    event_type: EventType enum member or plain string, e.g. "customer.created"
    customer:   who triggered the event, e.g. {"id": "cus_123", "email": "..."}
    entity:     the business object affected by the event, e.g. {"type": "order", "id": "ord_456"}.
                Defaults to {"type": <resource part of event_type>, "id": customer["id"]}
                when omitted — use this when customer and affected entity differ.
    data:       event properties dict
    source:     source system name
    context:    optional context dict
    consent:    optional consent dict
    occurred_at: ISO-8601 timestamp (defaults to now)
    event_id:   optional stable event id (UUID)
    external_event_id: provider-specific event id
    """
    et = _resolve_event_type(event_type)
    default_entity_type = et.split(".")[0] if "." in et else et
    resolved_entity: dict[str, Any] = entity if entity is not None else {
        "type": default_entity_type,
        "id": customer.get("id", ""),
    }

    envelope: dict[str, Any] = {
        "id": event_id or _generate_event_id(),
        "type": et,
        "occurred_at": occurred_at or _now_iso(),
        "source": source,
        "customer": customer,
        "entity": resolved_entity,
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
    """Raise EventValidationError if required fields are missing."""
    et = envelope.get("type", "")
    registry = get_registry()
    defn = registry.get(et)
    if defn is None:
        return  # unknown event type — allow pass-through

    missing: list[str] = []
    for req in defn.required_properties:
        # Support dot-path like "customer.id"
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
