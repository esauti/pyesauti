# 07 – Error Handling

The SDK uses a focused exception hierarchy. All exceptions extend `EsautiError`, which itself extends Python's built-in `Exception`.

---

## Exception hierarchy

```
Exception
└── EsautiError
    ├── ApiError           — non-2xx HTTP response from the server
    ├── EventValidationError — required event fields are missing
    └── TransportError     — network-level failure
```

Import them from the top-level package:

```python
from esauti import ApiError, EventValidationError, TransportError, EsautiError
```

---

## `ApiError`

Raised when the server returns a **non-2xx HTTP status code**.

### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `status_code` | `int` | HTTP status code (e.g. `404`, `422`, `500`) |
| `message` | `str` | Human-readable message (e.g. `"HTTP 404"`) |
| `body` | `dict` or `str` | Parsed response body |
| `headers` | `dict[str, str]` | Response headers |

### Example

```python
from esauti import ApiError

try:
    contact = client.api.contacts.get(99999)
except ApiError as e:
    print(e.status_code)  # 404
    print(e.message)      # "HTTP 404"
    print(e.body)         # {"errors": [{"message": "Contact not found"}]}

    if e.status_code == 401:
        print("Check your token")
    elif e.status_code == 404:
        print("Resource not found")
    elif e.status_code == 422:
        print("Validation error:", e.body)
    elif e.status_code >= 500:
        print("Server error — will be retried automatically")
```

---

## `EventValidationError`

Raised **before any network call** when required fields are missing from an event envelope. Catching this error is optional — it indicates a programming mistake in the caller.

### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `event_type` | `str` | The event type string (e.g. `"order.completed"`) |
| `missing` | `list[str]` | Dot-path fields that are required but absent |

### Example

```python
from esauti import EventValidationError

try:
    client.events.send(
        "order.completed",
        customer={"id": "cus_001"},
        # missing: entity.id, properties.currency, properties.value
    )
except EventValidationError as e:
    print(e.event_type)  # "order.completed"
    print(e.missing)     # ["entity.id", "properties.currency", "properties.value"]
```

> **Tip:** Consult [06 – Event Types Reference](06-event-types.md) for the required fields of each event type.

---

## `TransportError`

Raised on **network-level failures**: connection refused, DNS resolution failure, TLS error, or request timeout. Retryable network errors are retried automatically according to the retry policy; `TransportError` is raised only after all retry attempts are exhausted.

### Example

```python
from esauti import TransportError

try:
    client.api.contacts.list()
except TransportError as e:
    print(f"Network error: {e}")
    # The event has been written to the dead-letter file (events only)
```

---

## Catch-all

```python
from esauti import EsautiError

try:
    client.events.send(...)
except EsautiError as e:
    print(f"eSauti SDK error: {type(e).__name__}: {e}")
```

---

## Retryable errors

The SDK **automatically retries** requests that fail with these status codes. You only see `ApiError` after all retries are exhausted:

| Status code | Reason |
|-------------|--------|
| `408` | Request Timeout |
| `429` | Too Many Requests |
| `500` | Internal Server Error |
| `502` | Bad Gateway |
| `503` | Service Unavailable |
| `504` | Gateway Timeout |

Network errors (`TransportError`) are always retried up to `max_retries`.

See [08 – Reliability](08-reliability.md) for retry configuration.

---

## Failed events and the dead-letter sink

When an **event** exhausts all retries and still fails, the SDK writes the envelope to a dead-letter JSONL file (`deadletter/events.jsonl` by default) before re-raising the exception. This ensures no event is silently lost.

```python
# Read undelivered events after a failure
import json
from pathlib import Path

for line in Path("deadletter/events.jsonl").read_text().splitlines():
    entry = json.loads(line)
    print(entry["envelope"]["id"], entry["error"])
```

See [08 – Reliability](08-reliability.md) for custom dead-letter hooks.

---

## Next steps

→ [08 – Reliability](08-reliability.md)

