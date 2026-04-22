# 05 – Events Module

The Events module (`client.events`) lets you send canonical eSauti events from any Python application. It works **independently** of the REST API module — you can use events without making any REST API calls.

---

## Importing event types

```python
from esauti import EventType

# Access by enum member name (uppercase, dots → underscores)
EventType.CUSTOMER_CREATED       # "customer.created"
EventType.ORDER_COMPLETED        # "order.completed"
EventType.PAGE_VIEWED            # "page.viewed"

# You can also use a plain string
"customer.created"
```

See [06 – Event Types Reference](06-event-types.md) for the full list of 225 event types.

---

## Sending an event

### Minimal example

```python
receipt = client.events.send(
    EventType.CUSTOMER_CREATED,
    customer={"id": "cus_001", "email": "alice@example.com"},
)
```

### Full example

```python
receipt = client.events.send(
    EventType.ORDER_COMPLETED,
    customer={
        "id":    "cus_001",
        "email": "alice@example.com",
        "name":  "Alice Smith",
    },
    entity={
        "type": "order",
        "id":   "ord_789",
    },
    data={
        "total":    149.99,
        "currency": "USD",
        "items":    3,
    },
    context={
        "ip":         "203.0.113.42",
        "user_agent": "Mozilla/5.0 ...",
    },
    occurred_at="2026-04-19T10:00:00Z",
    source="my-shop",
    external_event_id="woo_order_789",
)
```

---

## `send()` parameter reference

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `event_type` | `EventType` or `str` | ✅ | Event type identifier |
| `customer` | `dict` | ✅ *(unless `envelope` given)* | Who triggered the event |
| `entity` | `dict` | ❌ | What was affected (order, product, ticket…) |
| `data` | `dict` | ❌ | Event-specific payload properties |
| `source` | `str` | ❌ | Override the source system name |
| `context` | `dict` | ❌ | Request context: IP, user-agent, locale… |
| `consent` | `dict` | ❌ | Consent flags or consent ID reference |
| `occurred_at` | `str` | ❌ | ISO-8601 timestamp (defaults to now UTC) |
| `event_id` | `str` | ❌ | Stable event ID; auto-generated if omitted |
| `external_event_id` | `str` | ❌ | Your internal reference for this event |
| `esauti` | `dict` | ❌ | eSauti visitor tracking context (see below) |
| `envelope` | `dict` | ❌ | Pass a pre-built envelope directly |
| `idempotency_key` | `str` | ❌ | Deduplication key; UUID auto-generated if omitted |

---

## `customer` vs `entity`

| Field | Meaning | Example |
|-------|---------|---------|
| `customer` | **Who** triggered the event (the person/user) | `{"id": "cus_001", "email": "alice@example.com"}` |
| `entity` | **What** was affected (an order, product, subscription…) | `{"type": "order", "id": "ord_789"}` |

When both are the same (e.g. a profile update) you can omit `entity` — it defaults to:

```python
{"type": "<first segment of event type>", "id": customer["id"]}
```

When they differ, **always pass both**:

```python
client.events.send(
    EventType.ORDER_REFUNDED,
    customer={"id": "cus_001"},
    entity={"type": "order", "id": "ord_789"},
    data={"amount": 49.99, "reason": "defective"},
)
```

---

## eSauti tracking context

If you have the eSauti visitor ID and/or device ID from a tracking pixel or cookie, attach them via the `esauti` parameter. This links the server-side event to the visitor's browser session for unified profile resolution.

```python
client.events.send(
    EventType.FORM_SUBMITTED,
    customer={"id": "cus_001", "email": "alice@example.com"},
    data={"form_id": "contact_us"},
    esauti={
        "id":        "123456",   # eSauti visitor/contact ID (from cookie)
        "device_id": "abc789",   # eSauti device ID (from cookie)
    },
)
```

Both `id` and `device_id` are optional. Only non-empty values are included in the envelope.

**Typical cookie names:**

| Cookie | Maps to |
|--------|---------|
| `esauti_ct_id` | `esauti.id` |
| `esauti_device_id` | `esauti.device_id` |

---

## Building an envelope without sending

Use `build()` to construct and inspect an envelope before deciding to send:

```python
envelope = client.events.build(
    EventType.PAGE_VIEWED,
    customer={"id": "cus_001"},
    data={"url": "/pricing", "title": "Pricing"},
)

print(envelope)
# {
#   "id": "evt_1713561600_47382",
#   "type": "page.viewed",
#   "occurred_at": "2026-04-19T10:00:00Z",
#   "source": "sdk",
#   "customer": {"id": "cus_001"},
#   "entity": {"type": "page", "id": "cus_001"},
#   "properties": {"url": "/pricing", "title": "Pricing"}
# }

# Send when ready
client.events.send(EventType.PAGE_VIEWED, envelope=envelope)
```

---

## Event envelope structure

```json
{
  "id": "evt_1713561600_47382",
  "type": "order.completed",
  "occurred_at": "2026-04-19T10:00:00Z",
  "source": "my-shop",
  "customer": {
    "id": "cus_001",
    "email": "alice@example.com"
  },
  "entity": {
    "type": "order",
    "id": "ord_789"
  },
  "properties": {
    "total": 149.99,
    "currency": "USD"
  },
  "esauti": {
    "id": "123456",
    "device_id": "abc789"
  }
}
```

Optional top-level fields: `external_event_id`, `context`, `consent`, `esauti`.

---

## Event ID format

Event IDs are auto-generated as:

```
evt_<unix_timestamp>_<5-digit-random>
```

Example: `evt_1713561600_47382`

This format is sortable by time and human-readable. You can override it by passing `event_id`.

---

## Headers sent with every event

| Header | Value |
|--------|-------|
| `Content-Type` | `application/json` |
| `X-eSauti-Source` | `source` value (default `"sdk"`) |
| `Idempotency-Key` | UUID (auto-generated or caller-supplied) |
| `X-Request-Id` | UUID (auto-generated per request) |
| `Authorization` | `Bearer <token>` *(if configured)* |
| `X-eSauti-Api-Key` | `<api_key>` *(if configured)* |
| `X-eSauti-Timestamp` | Unix timestamp *(if HMAC configured)* |
| `X-eSauti-Signature` | `sha256=<hex>` *(if HMAC configured)* |

---

## Validation

Before sending, the SDK validates required fields against the event registry. If a required field is missing, `EventValidationError` is raised **before any network call** is made:

```python
from esauti import EventValidationError

try:
    client.events.send(
        EventType.ORDER_COMPLETED,
        customer={"id": "cus_001"},
        # missing: entity.id, properties.currency, properties.value
    )
except EventValidationError as e:
    print(e.event_type)  # "order.completed"
    print(e.missing)     # ["entity.id", "properties.currency", "properties.value"]
```

Unknown event types (including `EventType.CUSTOM` and plain strings not in the registry) pass validation without error.

---

## Next steps

→ [06 – Event Types Reference](06-event-types.md)

