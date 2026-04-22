# 10 – Advanced

This guide covers advanced integration patterns: custom HTTP transports, testing, multi-tenant usage, and framework integration.

---

## Custom HTTP transport

The SDK's HTTP layer is abstracted behind the `HttpTransport` interface. You can replace the default `RequestsTransport` with any implementation — useful for using `httpx`, adding custom middleware, or writing tests.

### Interface

```python
from esauti.transport import HttpTransport, Response

class HttpTransport:
    def request(
        self,
        method: str,
        url: str,
        *,
        headers: dict | None = None,
        params: dict | None = None,
        json_body: dict | None = None,
    ) -> Response:
        ...
```

`Response` is a dataclass with:

| Field | Type | Description |
|-------|------|-------------|
| `status_code` | `int` | HTTP status code |
| `body` | `dict` or `str` | Parsed JSON body or raw string |
| `headers` | `dict[str, str]` | Response headers |

### Example — httpx transport

```python
import httpx
from esauti.transport import HttpTransport, Response
from esauti.exceptions import ApiError, TransportError

class HttpxTransport(HttpTransport):
    def __init__(self, **kwargs):
        self._client = httpx.Client(**kwargs)

    def request(self, method, url, *, headers=None, params=None, json_body=None):
        try:
            r = self._client.request(
                method, url,
                headers=headers or {},
                params=params,
                json=json_body,
            )
        except httpx.RequestError as exc:
            raise TransportError(str(exc)) from exc

        body = r.json() if r.headers.get("content-type", "").startswith("application/json") else r.text
        if not r.is_success:
            raise ApiError(r.status_code, body, dict(r.headers))
        return Response(status_code=r.status_code, body=body, headers=dict(r.headers))

    def close(self):
        self._client.close()

# Use it
from esauti import EsautiClient

client = EsautiClient(
    base_url="...",
    token="...",
    transport=HttpxTransport(timeout=30.0),
)
```

---

## Testing with a mock transport

The SDK accepts a `transport` parameter for dependency injection — ideal for unit tests:

```python
from esauti.transport import Response

class MockTransport:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def request(self, method, url, *, headers=None, params=None, json_body=None):
        self.calls.append({
            "method": method, "url": url,
            "headers": headers, "body": json_body,
        })
        return self.responses.pop(0)

# In a test
from esauti import EsautiClient, EventType

def test_event_send():
    transport = MockTransport([Response(200, {}, {"status": "ok"})])
    client = EsautiClient(base_url="https://example.com", token="tok", transport=transport)

    client.events.send(EventType.PAGE_VIEWED, customer={"id": "cus_1"})

    assert len(transport.calls) == 1
    assert transport.calls[0]["method"] == "POST"
    assert "Idempotency-Key" in transport.calls[0]["headers"]
```

---

## Multi-tenant usage

Create one `EsautiClient` per tenant when tenants have different credentials or base URLs:

```python
from esauti import EsautiClient

def get_tenant_client(tenant) -> EsautiClient:
    return EsautiClient(
        base_url=tenant.esauti_url,
        token=tenant.esauti_token,
        hmac_secret=tenant.esauti_hmac_secret,
        source=f"myapp-{tenant.slug}",
    )

# Use and close per request (or cache per tenant)
with get_tenant_client(tenant) as client:
    client.events.send(EventType.ORDER_COMPLETED, customer={"id": order.customer_id})
```

> **Connection pooling:** If you cache clients per tenant (recommended for high-traffic scenarios), call `client.close()` on application shutdown to release connections.

---

## Using events without the REST API

The events module is fully independent. You can import and use `EventsClient` directly:

```python
from esauti.events.client import EventsClient
from esauti.transport import RequestsTransport
from esauti.auth import BearerAuth, HmacAuth, CompositeAuth
from esauti.retry import RetryPolicy

auth = CompositeAuth(BearerAuth("token"), HmacAuth("secret"))
transport = RequestsTransport(auth=auth, timeout=10)

events = EventsClient(
    transport,
    base_url="https://your-instance.esauti.com",
    events_endpoint="/v1/inbound/event",
    source="my-app",
    retry_policy=RetryPolicy(max_attempts=3),
)

events.send("page.viewed", customer={"id": "cus_1"})
```

---

## Extending `EsautiClient`

Subclass `EsautiClient` to add application-specific helpers:

```python
from esauti import EsautiClient, EventType

class MyAppClient(EsautiClient):
    def track_order(self, order):
        return self.events.send(
            EventType.ORDER_COMPLETED,
            customer={"id": str(order.customer_id), "email": order.customer_email},
            entity={"type": "order", "id": str(order.id)},
            data={
                "total":    float(order.total),
                "currency": order.currency,
                "items":    order.item_count,
            },
            source="myapp",
        )

# Usage
client = MyAppClient(base_url="...", token="...")
client.track_order(order)
```

---

## Sending a custom / non-registry event

Use `EventType.CUSTOM` (or any string not in the registry) to bypass field validation:

```python
client.events.send(
    "my_app.widget_clicked",
    customer={"id": "cus_001"},
    data={"widget_id": "hero_cta", "placement": "homepage"},
)
```

Unknown event types pass through validation without error.

---

## Accessing the raw envelope

Build the envelope first, inspect or mutate it, then send:

```python
envelope = client.events.build(
    "order.completed",
    customer={"id": "cus_001"},
    entity={"type": "order", "id": "ord_789"},
    data={"total": 149.99, "currency": "USD"},
)

# Add a custom field
envelope["my_custom_field"] = "value"

# Send the modified envelope
client.events.send("order.completed", envelope=envelope)
```

---

## Running the test suite

```bash
# Install dev dependencies
pip install "esauti[dev]"

# Run all tests
pytest

# With coverage
pytest --cov=esauti --cov-report=term-missing

# Run a specific test file
pytest tests/test_events.py -v
```

---

← [09 – Logging](09-logging.md) · [Index](index.md)

