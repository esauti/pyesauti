#!/usr/bin/env python3
"""Generator — test and example files."""
import pathlib

BASE = pathlib.Path(__file__).parent

def w(rel, content):
    p = BASE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    print(f"  wrote {rel}")


# ── tests/conftest.py ────────────────────────────────────────────────────────
w("tests/conftest.py", """\
\"\"\"Shared pytest fixtures.\"\"\"
import pytest
from esauti.transport import HttpTransport, Response


class MockTransport(HttpTransport):
    \"\"\"Configurable in-memory transport for tests.\"\"\"

    def __init__(self, responses=None):
        self.calls = []
        self._responses = list(responses or [])
        self._default = Response(200, {}, {})

    def set_responses(self, *responses):
        self._responses = list(responses)

    def request(self, method, url, *, headers=None, params=None, json_body=None):
        self.calls.append({
            \"method\": method,
            \"url\": url,
            \"headers\": headers or {},
            \"params\": params,
            \"json_body\": json_body,
        })
        if self._responses:
            r = self._responses.pop(0)
            if isinstance(r, Exception):
                raise r
            return r
        return self._default


@pytest.fixture
def mock_transport():
    return MockTransport()
""")

# ── tests/test_auth.py ───────────────────────────────────────────────────────
w("tests/test_auth.py", """\
\"\"\"Tests — authentication providers.\"\"\"
import hashlib
import hmac as _hmac
import time

from esauti.auth import BearerAuth, HmacAuth, CompositeAuth, ApiKeyAuth


def test_bearer_auth_header():
    auth = BearerAuth(\"my-token\")
    headers = auth.sign(\"GET\", \"/contacts\", \"\", {})
    assert headers[\"Authorization\"] == \"Bearer my-token\"


def test_api_key_auth_header():
    auth = ApiKeyAuth(\"k123\")
    headers = auth.sign(\"GET\", \"/contacts\", \"\", {})
    assert headers[\"X-eSauti-Api-Key\"] == \"k123\"


def test_hmac_signature_correctness():
    secret = \"super-secret\"
    auth = HmacAuth(secret)
    method, path, body = \"POST\", \"/api/integrations/events\", '{\"type\":\"order.created\"}'

    headers = auth.sign(method, path, body, {})
    assert \"X-eSauti-Timestamp\" in headers
    assert \"X-eSauti-Signature\" in headers
    sig = headers[\"X-eSauti-Signature\"]
    assert sig.startswith(\"sha256=\")

    # Verify manually
    ts = headers[\"X-eSauti-Timestamp\"]
    base = \"\\n\".join([method.upper(), path, ts, body])
    expected = _hmac.new(secret.encode(), base.encode(), hashlib.sha256).hexdigest()
    assert sig == f\"sha256={expected}\"


def test_hmac_verify_utility():
    secret = \"secret\"
    method, path, body = \"POST\", \"/events\", '{}'
    ts = str(int(time.time()))
    base = \"\\n\".join([method.upper(), path, ts, body])
    sig = \"sha256=\" + _hmac.new(secret.encode(), base.encode(), hashlib.sha256).hexdigest()

    assert HmacAuth.verify(secret, method, path, ts, body, sig)
    assert not HmacAuth.verify(secret, method, path, ts, body, \"sha256=badhash\")


def test_composite_auth_merges_headers():
    auth = CompositeAuth(BearerAuth(\"tok\"), HmacAuth(\"sec\"))
    headers = auth.sign(\"POST\", \"/path\", \"body\", {})
    assert \"Authorization\" in headers
    assert \"X-eSauti-Signature\" in headers
    assert \"X-eSauti-Timestamp\" in headers
""")

# ── tests/test_events.py ─────────────────────────────────────────────────────
w("tests/test_events.py", """\
\"\"\"Tests — events module.\"\"\"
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
    assert \"customer.created\" in reg


def test_registry_required_fields():
    reg = get_registry()
    defn = reg[\"customer.created\"]
    assert \"occurred_at\" in defn.required_properties
    assert \"source\" in defn.required_properties
    assert \"customer.id\" in defn.required_properties


def test_event_type_enum():
    from esauti.events.registry import get_event_type_enum
    EventType = get_event_type_enum()
    assert EventType[\"CUSTOMER_CREATED\"].value == \"customer.created\"
    assert EventType[\"ORDER_CREATED\"].value == \"order.created\"


# ── builder ──────────────────────────────────────────────────────────────────

def test_build_envelope_defaults():
    env = build_envelope(
        \"order.created\",
        identity={\"id\": \"cus_1\"},
        data={\"value\": 99.0},
    )
    assert env[\"type\"] == \"order.created\"
    assert env[\"customer\"][\"id\"] == \"cus_1\"
    assert env[\"properties\"][\"value\"] == 99.0
    assert \"id\" in env
    assert \"occurred_at\" in env


def test_build_envelope_with_enum():
    from esauti.events.registry import get_event_type_enum
    EventType = get_event_type_enum()
    env = build_envelope(
        EventType[\"CUSTOMER_CREATED\"],
        identity={\"id\": \"c1\"},
        source=\"test\",
    )
    assert env[\"type\"] == \"customer.created\"
    assert env[\"source\"] == \"test\"


def test_validate_envelope_passes():
    env = build_envelope(
        \"customer.created\",
        identity={\"id\": \"cus_x\"},
        source=\"myapp\",
    )
    validate_envelope(env)  # should not raise


def test_validate_envelope_missing_required():
    env = {
        \"type\": \"customer.created\",
        \"occurred_at\": \"2026-01-01T00:00:00Z\",
        \"source\": \"app\",
        # missing customer.id
        \"customer\": {},
    }
    with pytest.raises(EventValidationError) as exc_info:
        validate_envelope(env)
    assert \"customer.id\" in exc_info.value.missing


def test_validate_unknown_event_type_passes():
    env = {\"type\": \"totally.unknown\", \"occurred_at\": \"now\"}
    validate_envelope(env)  # unknown types are allowed


# ── idempotency key ──────────────────────────────────────────────────────────

def test_idempotency_key_generated():
    transport = MockTransport([Response(200, {}, {\"status\": \"ok\"})])
    client = EventsClient(
        transport,
        base_url=\"https://example.com\",
        retry_policy=RetryPolicy(max_attempts=1),
    )
    client.send(\"customer.login\", identity={\"id\": \"c1\"}, source=\"app\")
    call = transport.calls[0]
    assert \"Idempotency-Key\" in call[\"headers\"]
    ikey = call[\"headers\"][\"Idempotency-Key\"]
    assert len(ikey) == 36  # UUID format


def test_idempotency_key_custom():
    transport = MockTransport([Response(200, {}, {})])
    client = EventsClient(
        transport,
        base_url=\"https://example.com\",
        retry_policy=RetryPolicy(max_attempts=1),
    )
    client.send(
        \"customer.login\",
        identity={\"id\": \"c1\"},
        source=\"app\",
        idempotency_key=\"my-fixed-key\",
    )
    assert transport.calls[0][\"headers\"][\"Idempotency-Key\"] == \"my-fixed-key\"
""")

# ── tests/test_retry.py ──────────────────────────────────────────────────────
w("tests/test_retry.py", """\
\"\"\"Tests — retry policy.\"\"\"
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
    assert p.should_retry(0, 500)
    assert p.should_retry(1, 503)
    assert not p.should_retry(3, 500)
    assert not p.should_retry(0, 404)
    assert p.should_retry(0, None)  # network error


def test_retry_on_500_then_success():
    transport = MockTransport([
        ApiError(500, {\"errors\": []}, {}),
        ApiError(503, {}, {}),
        Response(200, {}, {\"status\": \"ok\"}),
    ])
    deadletter_records = []
    sink = DeadLetterSink(hook=lambda env, err: deadletter_records.append((env, err)))
    client = EventsClient(
        transport,
        base_url=\"https://example.com\",
        retry_policy=RetryPolicy(max_attempts=3, base_delay=0),
        dead_letter=sink,
    )
    with patch.object(RetryPolicy, \"wait\"):
        result = client.send(\"customer.login\", identity={\"id\": \"c1\"}, source=\"app\")
    assert result == {\"status\": \"ok\"}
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
        base_url=\"https://example.com\",
        retry_policy=RetryPolicy(max_attempts=3, base_delay=0),
        dead_letter=sink,
    )
    with patch.object(RetryPolicy, \"wait\"):
        with pytest.raises(ApiError):
            client.send(\"customer.login\", identity={\"id\": \"c1\"}, source=\"app\")
    assert len(deadletter_records) == 1
    assert deadletter_records[0][0][\"type\"] == \"customer.login\"


def test_backoff_delay_increases():
    p = RetryPolicy(max_attempts=5, base_delay=1.0, backoff_factor=2.0, jitter=False)
    d0 = p.get_delay(0)  # 1.0
    d1 = p.get_delay(1)  # 2.0
    d2 = p.get_delay(2)  # 4.0
    assert d1 > d0
    assert d2 > d1
""")

# ── tests/test_api.py ────────────────────────────────────────────────────────
w("tests/test_api.py", """\
\"\"\"Tests — OpenAPI module request formatting.\"\"\"
import pytest
from esauti.api.client import ApiClient
from esauti.transport import Response
from tests.conftest import MockTransport


@pytest.fixture
def api(mock_transport):
    mock_transport.set_responses(Response(200, {}, {\"contacts\": [], \"total\": 0}))
    return ApiClient(mock_transport, \"https://example.com/api\"), mock_transport


def test_list_contacts_url(api):
    client, transport = api
    client.contacts.list(limit=5)
    call = transport.calls[0]
    assert call[\"method\"] == \"GET\"
    assert call[\"url\"] == \"https://example.com/api/contacts\"
    assert call[\"params\"] == {\"limit\": 5}


def test_get_contact_url():
    transport = MockTransport([Response(200, {}, {\"contact\": {\"id\": 1}})])
    client = ApiClient(transport, \"https://example.com/api\")
    client.contacts.get(1)
    call = transport.calls[0]
    assert call[\"url\"] == \"https://example.com/api/contacts/1\"
    assert call[\"method\"] == \"GET\"


def test_create_contact_url():
    transport = MockTransport([Response(200, {}, {\"contact\": {\"id\": 2}})])
    client = ApiClient(transport, \"https://example.com/api\")
    client.contacts.create({\"firstname\": \"Jane\", \"email\": \"jane@example.com\"})
    call = transport.calls[0]
    assert call[\"url\"] == \"https://example.com/api/contacts/new\"
    assert call[\"method\"] == \"POST\"
    assert call[\"json_body\"][\"email\"] == \"jane@example.com\"


def test_update_contact_url():
    transport = MockTransport([Response(200, {}, {\"contact\": {\"id\": 2}})])
    client = ApiClient(transport, \"https://example.com/api\")
    client.contacts.update(2, {\"lastname\": \"Doe\"})
    call = transport.calls[0]
    assert call[\"url\"] == \"https://example.com/api/contacts/2/edit\"
    assert call[\"method\"] == \"PATCH\"


def test_delete_contact_url():
    transport = MockTransport([Response(200, {}, {\"contact\": {\"id\": 2}})])
    client = ApiClient(transport, \"https://example.com/api\")
    client.contacts.delete(2)
    call = transport.calls[0]
    assert call[\"url\"] == \"https://example.com/api/contacts/2/delete\"
    assert call[\"method\"] == \"DELETE\"


def test_generic_call():
    transport = MockTransport([Response(200, {}, {\"campaigns\": []})])
    client = ApiClient(transport, \"https://example.com/api\")
    client.call(\"GET\", \"/campaigns\", params={\"limit\": 10})
    call = transport.calls[0]
    assert call[\"url\"] == \"https://example.com/api/campaigns\"
    assert call[\"params\"] == {\"limit\": 10}
""")

# ── examples/call_api.py ─────────────────────────────────────────────────────
w("examples/call_api.py", """\
\"\"\"
Example — calling normal OpenAPI endpoints.

Usage:
    ESAUTI_TOKEN=your_token python examples/call_api.py
\"\"\"
import os
from esauti import EsautiClient

BASE_URL = os.getenv(\"ESAUTI_BASE_URL\", \"https://mautic.example.com/api\")
TOKEN = os.getenv(\"ESAUTI_TOKEN\", \"change-me\")

client = EsautiClient(base_url=BASE_URL, token=TOKEN, debug=True)

# List contacts (first 5)
contacts = client.api.contacts.list(limit=5)
print(\"Contacts:\", contacts)

# Create a contact
new_contact = client.api.contacts.create({
    \"firstname\": \"Jane\",
    \"lastname\": \"Doe\",
    \"email\": \"jane@example.com\",
})
print(\"Created:\", new_contact)

client.close()
""")

# ── examples/send_event.py ───────────────────────────────────────────────────
w("examples/send_event.py", """\
\"\"\"
Example — sending an event via events.send().

Usage:
    ESAUTI_TOKEN=your_token python examples/send_event.py
\"\"\"
import os
from esauti import EsautiClient
from esauti.events import EventType

BASE_URL = os.getenv(\"ESAUTI_BASE_URL\", \"https://mautic.example.com\")
TOKEN = os.getenv(\"ESAUTI_TOKEN\", \"change-me\")

client = EsautiClient(base_url=BASE_URL, token=TOKEN)

receipt = client.events.send(
    EventType[\"CUSTOMER_CREATED\"],
    identity={
        \"id\": \"cus_001\",
        \"email\": \"alice@example.com\",
    },
    data={
        \"status\": \"active\",
    },
    source=\"my-app\",
)
print(\"Receipt:\", receipt)

client.close()
""")

# ── examples/hmac_signing.py ─────────────────────────────────────────────────
w("examples/hmac_signing.py", """\
\"\"\"
Example — enabling HMAC signing for events.

Usage:
    ESAUTI_TOKEN=your_token ESAUTI_HMAC_SECRET=secret python examples/hmac_signing.py
\"\"\"
import os
from esauti import EsautiClient

BASE_URL = os.getenv(\"ESAUTI_BASE_URL\", \"https://mautic.example.com\")
TOKEN = os.getenv(\"ESAUTI_TOKEN\", \"change-me\")
HMAC_SECRET = os.getenv(\"ESAUTI_HMAC_SECRET\", \"my-hmac-secret\")

# Pass hmac_secret to enable HMAC signing on every event send
client = EsautiClient(
    base_url=BASE_URL,
    token=TOKEN,
    hmac_secret=HMAC_SECRET,
    debug=True,  # logs X-eSauti-Signature: [REDACTED]
)

receipt = client.events.send(
    \"order.created\",
    identity={\"id\": \"cus_456\", \"email\": \"bob@example.com\"},
    data={
        \"entity\": {\"id\": \"ord_789\"},
        \"value\": 149.99,
        \"currency\": \"USD\",
    },
    source=\"shopify\",
)
print(\"Receipt:\", receipt)

client.close()
""")

print("All test and example files written.")

