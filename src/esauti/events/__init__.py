"""eSauti events module."""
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
