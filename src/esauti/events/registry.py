"""eSauti Python SDK — event type registry loader."""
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
