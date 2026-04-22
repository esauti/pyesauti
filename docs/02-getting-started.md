# 02 – Getting Started

This guide walks you through the two most common tasks in under 5 minutes:

1. Calling the REST API (list & create contacts)
2. Sending a behavioural event

---

## Prerequisites

- SDK installed (`pip install esauti`)
- A running eSauti instance with a valid bearer token

---

## Step 1 – Create the client

```python
from esauti import EsautiClient

client = EsautiClient(
    base_url="https://your-instance.esauti.com",
    token="YOUR_BEARER_TOKEN",
)
```

Use a **context manager** to ensure the HTTP connection is closed automatically:

```python
with EsautiClient(base_url="...", token="...") as client:
    # your code here
    pass
# connection closed automatically
```

---

## Step 2 – Call the REST API

### List contacts

```python
result = client.api.contacts.list(limit=10, start=0)

for contact in result.get("contacts", {}).values():
    email = contact["fields"]["core"]["email"]["value"]
    print(email)
```

### Create a contact

```python
new_contact = client.api.contacts.create({
    "firstname": "Alice",
    "lastname":  "Smith",
    "email":     "alice@example.com",
})

print("Created contact ID:", new_contact["contact"]["id"])
```

---

## Step 3 – Send a behavioural event

```python
from esauti import EventType

receipt = client.events.send(
    EventType.CUSTOMER_CREATED,
    customer={
        "id":    "cus_001",
        "email": "alice@example.com",
    },
    data={
        "status": "active",
        "plan":   "pro",
    },
    source="my-app",
)

print("Event receipt:", receipt)
```

### Send an order event (customer ≠ entity)

When the person triggering the event is different from the affected business object, pass both `customer` and `entity`:

```python
receipt = client.events.send(
    EventType.ORDER_COMPLETED,
    customer={
        "id":    "cus_001",
        "email": "alice@example.com",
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
)
```

---

## Step 4 – Close the client

```python
client.close()
```

Or use the context manager — it calls `close()` automatically.

---

## Complete example

```python
import os
from esauti import EsautiClient, EventType

with EsautiClient(
    base_url=os.environ["ESAUTI_BASE_URL"],
    token=os.environ["ESAUTI_TOKEN"],
) as client:

    # REST API
    contacts = client.api.contacts.list(limit=5)
    print(f"Found {len(contacts.get('contacts', {}))} contacts")

    # Event
    receipt = client.events.send(
        EventType.PAGE_VIEWED,
        customer={"id": "cus_001"},
        data={"url": "/pricing", "title": "Pricing"},
        source="website",
    )
    print("Event sent:", receipt)
```

---

## Next steps

- [03 – Authentication](03-authentication.md) — learn about Bearer tokens, HMAC signing, and API keys
- [04 – REST API Module](04-api-module.md) — full reference for all resource methods
- [05 – Events Module](05-events-module.md) — full reference for event building and sending

