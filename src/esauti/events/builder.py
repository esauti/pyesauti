"""eSauti Python SDK — event envelope builder + validator."""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Any

from ..exceptions import EventValidationError
from .registry import get_registry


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
    identity: dict[str, Any],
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
    identity:   customer identity dict, e.g. {"id": "cus_123", "email": "..."}
    data:       event properties dict
    source:     source system name
    context:    optional context dict
    consent:    optional consent dict
    occurred_at: ISO-8601 timestamp (defaults to now)
    event_id:   optional stable event id (UUID)
    external_event_id: provider-specific event id
    """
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
