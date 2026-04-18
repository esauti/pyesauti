"""Tests — events module."""
import pytest
from esauti.events.builder import build_envelope, validate_envelope
from esauti.events.registry import get_registry, reload_registry
from esauti.exceptions import EventValidationError
from esauti.events.client import EventsClient
from esauti.transport import Response
from esauti.retry import RetryPolicy
from esauti.deadletter import DeadLetterSink
from tests.conftest import MockTransport


# ── registry ────────────────────────────────────────────────────────────────

def test_registry_loads():
    reg = get_registry()
    assert len(reg) > 0
    assert "customer.created" in reg


def test_registry_required_fields():
    reg = get_registry()
    defn = reg["customer.created"]
    assert "occurred_at" in defn.required_properties
    assert "source" in defn.required_properties
    assert "customer.id" in defn.required_properties


def test_event_type_enum():
    from esauti.events.registry import get_event_type_enum
    EventType = get_event_type_enum()
    assert EventType["CUSTOMER_CREATED"].value == "customer.created"
    assert EventType["ORDER_CREATED"].value == "order.created"


# ── builder ──────────────────────────────────────────────────────────────────

def test_build_envelope_defaults():
    env = build_envelope(
        "order.created",
        identity={"id": "cus_1"},
        data={"value": 99.0},
    )
    assert env["type"] == "order.created"
    assert env["customer"]["id"] == "cus_1"
    assert env["properties"]["value"] == 99.0
    assert "id" in env
    assert "occurred_at" in env


def test_build_envelope_with_enum():
    from esauti.events.registry import get_event_type_enum
    EventType = get_event_type_enum()
    env = build_envelope(
        EventType["CUSTOMER_CREATED"],
        identity={"id": "c1"},
        source="test",
    )
    assert env["type"] == "customer.created"
    assert env["source"] == "test"


def test_validate_envelope_passes():
    env = build_envelope(
        "customer.created",
        identity={"id": "cus_x"},
        source="myapp",
    )
    validate_envelope(env)  # should not raise


def test_validate_envelope_missing_required():
    env = {
        "type": "customer.created",
        "occurred_at": "2026-01-01T00:00:00Z",
        "source": "app",
        # missing customer.id
        "customer": {},
    }
    with pytest.raises(EventValidationError) as exc_info:
        validate_envelope(env)
    assert "customer.id" in exc_info.value.missing


def test_validate_unknown_event_type_passes():
    env = {"type": "totally.unknown", "occurred_at": "now"}
    validate_envelope(env)  # unknown types are allowed


# ── idempotency key ──────────────────────────────────────────────────────────

def test_idempotency_key_generated():
    transport = MockTransport([Response(200, {}, {"status": "ok"})])
    client = EventsClient(
        transport,
        base_url="https://example.com",
        retry_policy=RetryPolicy(max_attempts=1),
    )
    client.send("customer.login", identity={"id": "c1"}, source="app")
    call = transport.calls[0]
    assert "Idempotency-Key" in call["headers"]
    ikey = call["headers"]["Idempotency-Key"]
    assert len(ikey) == 36  # UUID format


def test_idempotency_key_custom():
    transport = MockTransport([Response(200, {}, {})])
    client = EventsClient(
        transport,
        base_url="https://example.com",
        retry_policy=RetryPolicy(max_attempts=1),
    )
    client.send(
        "customer.login",
        identity={"id": "c1"},
        source="app",
        idempotency_key="my-fixed-key",
    )
    assert transport.calls[0]["headers"]["Idempotency-Key"] == "my-fixed-key"
