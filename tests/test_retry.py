"""Tests — retry policy."""
import pytest
from unittest.mock import patch
from esauti.retry import RetryPolicy, RETRYABLE_STATUS_CODES
from esauti.exceptions import ApiError, TransportError
from esauti.transport import Response
from tests.conftest import MockTransport
from esauti.events.client import EventsClient
from esauti.deadletter import DeadLetterSink


def test_retryable_status_codes():
    assert 429 in RETRYABLE_STATUS_CODES
    assert 500 in RETRYABLE_STATUS_CODES
    assert 503 in RETRYABLE_STATUS_CODES
    assert 200 not in RETRYABLE_STATUS_CODES
    assert 404 not in RETRYABLE_STATUS_CODES


def test_retry_policy_should_retry():
    p = RetryPolicy(max_attempts=3)
    assert p.should_retry(0, 500)   # attempt 0 of 3 → can retry (1 more)
    assert p.should_retry(1, 503)   # attempt 1 of 3 → can retry (1 more)
    assert not p.should_retry(2, 500)  # attempt 2 of 3 → exhausted
    assert not p.should_retry(0, 404)  # non-retryable status
    assert p.should_retry(0, None)  # network error


def test_retry_on_500_then_success():
    transport = MockTransport([
        ApiError(500, {"errors": []}, {}),
        ApiError(503, {}, {}),
        Response(200, {}, {"status": "ok"}),
    ])
    deadletter_records = []
    sink = DeadLetterSink(hook=lambda env, err: deadletter_records.append((env, err)))
    client = EventsClient(
        transport,
        base_url="https://example.com",
        retry_policy=RetryPolicy(max_attempts=3, base_delay=0),
        dead_letter=sink,
    )
    with patch.object(RetryPolicy, "wait"):
        result = client.send("customer.login", customer={"id": "c1"}, source="app")
    assert result == {"status": "ok"}
    assert len(transport.calls) == 3
    assert len(deadletter_records) == 0


def test_retry_exhausted_writes_dead_letter():
    transport = MockTransport([
        ApiError(500, {}, {}),
        ApiError(500, {}, {}),
        ApiError(500, {}, {}),
    ])
    deadletter_records = []
    sink = DeadLetterSink(hook=lambda env, err: deadletter_records.append((env, err)))
    client = EventsClient(
        transport,
        base_url="https://example.com",
        retry_policy=RetryPolicy(max_attempts=3, base_delay=0),
        dead_letter=sink,
    )
    with patch.object(RetryPolicy, "wait"):
        with pytest.raises(ApiError):
            client.send("customer.login", customer={"id": "c1"}, source="app")
    assert len(deadletter_records) == 1
    assert deadletter_records[0][0]["type"] == "customer.login"


def test_backoff_delay_increases():
    p = RetryPolicy(max_attempts=5, base_delay=1.0, backoff_factor=2.0, jitter=False)
    d0 = p.get_delay(0)  # 1.0
    d1 = p.get_delay(1)  # 2.0
    d2 = p.get_delay(2)  # 4.0
    assert d1 > d0
    assert d2 > d1
