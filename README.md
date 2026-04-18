# eSauti Python SDK

Production-ready Python SDK for eSauti. Supports both the REST API (OpenAPI-backed) and the Event Injection API (registry-driven).

## Requirements

- Python 3.10+
- `requests >= 2.31`
- `PyYAML >= 6.0`

## Installation

```bash
pip install esauti
```

Or from source:

```bash
git clone https://github.com/esauti/esauti-python
cd esauti-python
pip install -e ".[dev]"
```

## Quick Start

### REST API

```python
from esauti import EsautiClient

client = EsautiClient(
    base_url="https://your-instance.example.com/api",
    token="YOUR_BEARER_TOKEN",
)

# List contacts
contacts = client.api.contacts.list(limit=10)
print(contacts)

# Create a contact
contact = client.api.contacts.create({"firstname": "Jane", "email": "jane@example.com"})
print(contact)
```

### Event Injection

```python
from esauti import EsautiClient
from esauti.events import EventType

client = EsautiClient(
    base_url="https://your-instance.example.com",
    token="YOUR_BEARER_TOKEN",
)

receipt = client.events.send(
    EventType.CUSTOMER_CREATED,
    identity={"id": "cus_123", "email": "jane@example.com"},
    data={"status": "active"},
    source="my-app",
)
print(receipt)
```

### HMAC Signing

```python
from esauti import EsautiClient

client = EsautiClient(
    base_url="https://your-instance.example.com",
    token="YOUR_BEARER_TOKEN",
    hmac_secret="your-hmac-secret",
)

receipt = client.events.send(
    "order.created",
    identity={"id": "cus_456"},
    data={"value": 99.99, "currency": "USD"},
    source="shopify",
)
```

## Configuration

```python
client = EsautiClient(
    base_url="https://...",
    token="...",
    hmac_secret=None,           # optional HMAC secret for event signing
    timeout=30.0,               # request timeout in seconds
    max_retries=3,              # max retry attempts
    debug=False,                # enable debug logging
    redact_pii=False,           # redact email/phone in logs
    events_endpoint="/api/integrations/events",  # override events URL
    source="sdk",               # X-eSauti-Source header value
)
```

## Running Tests

```bash
pip install -e ".[dev]"
pytest
```

## Project Structure

```
src/esauti/
├── __init__.py         # Public API
├── client.py           # EsautiClient entrypoint
├── auth.py             # BearerAuth, HmacAuth, CompositeAuth
├── transport.py        # HttpTransport abstraction + requests impl
├── retry.py            # RetryPolicy with exponential backoff + jitter
├── exceptions.py       # ApiError, EventValidationError
├── _logging.py         # Redacting structured logger
├── deadletter.py       # DeadLetter sink (JSONL file or custom hook)
├── api/
│   ├── __init__.py
│   └── client.py       # OpenAPI module (contacts, campaigns, etc.)
└── events/
    ├── __init__.py
    ├── registry.py     # EventType enum + registry loader
    ├── builder.py      # Event envelope builder + validator
    └── client.py       # EventsClient (build / send)
```

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

