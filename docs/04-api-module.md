# 04 – REST API Module

Access the eSauti REST API through `client.api`. Each resource is available as an attribute that exposes standard CRUD operations.

```python
from esauti import EsautiClient

client = EsautiClient(base_url="https://your-instance.esauti.com", token="TOKEN")

# resource sub-clients
client.api.contacts
client.api.campaigns
client.api.categories
# ... etc.
```

All methods return a `dict` parsed from the JSON response. Non-2xx responses raise `ApiError`.

---

## Available resources

| Attribute | Endpoint prefix | Notes |
|-----------|----------------|-------|
| `client.api.contacts` | `/contacts` | Extended methods available |
| `client.api.campaigns` | `/campaigns` | |
| `client.api.categories` | `/categories` | |
| `client.api.assets` | `/assets` | |
| `client.api.forms` | `/forms` | |
| `client.api.notifications` | `/notifications` | |
| `client.api.point_groups` | `/pointgroups` | |
| `client.api.reports` | `/reports` | |
| `client.api.sms` | `/smses` | |
| `client.api.fields` | `/fields/contact` | Contact custom fields |
| `client.api.company_fields` | `/fields/company` | Company custom fields |

---

## Standard CRUD operations

Every resource exposes the same five methods:

### `list(**params)` — GET /{resource}

```python
result = client.api.contacts.list(limit=50, start=0)
result = client.api.campaigns.list(orderBy="id", orderByDir="desc")
```

Query parameters are passed as keyword arguments.

### `get(resource_id, **params)` — GET /{resource}/{id}

```python
contact  = client.api.contacts.get(42)
campaign = client.api.campaigns.get("c_123")
```

### `create(body)` — POST /{resource}/new

```python
contact = client.api.contacts.create({
    "firstname": "Alice",
    "lastname":  "Smith",
    "email":     "alice@example.com",
    "mobile":    "+14155550100",
})
```

### `update(resource_id, body, method="PATCH")` — PATCH /{resource}/{id}/edit

```python
contact = client.api.contacts.update(42, {
    "firstname": "Alicia",
})
```

Pass `method="PUT"` to force a full replacement:

```python
client.api.contacts.update(42, full_body, method="PUT")
```

### `delete(resource_id)` — DELETE /{resource}/{id}/delete

```python
result = client.api.contacts.delete(42)
```

---

## Contacts — extended methods

The `contacts` resource has additional methods beyond standard CRUD.

### `add_utm(contact_id, body)`

Add UTM tracking data to a contact:

```python
client.api.contacts.add_utm(42, {
    "utm_source":   "newsletter",
    "utm_medium":   "email",
    "utm_campaign": "spring_sale",
    "utm_content":  "header_cta",
    "utm_term":     "marketing+automation",
})
```

### `remove_utm(contact_id, utm_id)`

Remove a UTM tag from a contact:

```python
client.api.contacts.remove_utm(contact_id=42, utm_id=7)
```

### `segments(contact_id)`

List all segments a contact belongs to:

```python
segments = client.api.contacts.segments(42)
```

### `campaigns(contact_id)`

List all campaigns a contact is enrolled in:

```python
campaigns = client.api.contacts.campaigns(42)
```

### `notes(contact_id)`

List all notes for a contact:

```python
notes = client.api.contacts.notes(42)
```

### `dnc(contact_id, channel, reason, comments)`

Add a contact to the Do-Not-Contact list:

```python
client.api.contacts.dnc(
    contact_id=42,
    channel="email",           # "email" | "sms" | "push" | etc.
    reason=3,                  # 1=unsubscribed, 2=bounced, 3=manual
    comments="User requested removal via support ticket",
)
```

---

## Custom fields

Contact and company custom fields are available via dedicated resources:

```python
# List all contact custom fields
fields = client.api.fields.list()

# List all company custom fields
company_fields = client.api.company_fields.list()
```

---

## Generic / low-level call

For endpoints not covered by a typed resource, use the generic `call()` method:

```python
result = client.api.call(
    "GET",
    "/custom/endpoint",
    params={"filter": "active"},
)

result = client.api.call(
    "POST",
    "/webhooks/triggers",
    body={"event": "contact.created"},
)
```

---

## Pagination

The eSauti REST API uses `start` and `limit` for pagination:

```python
PAGE_SIZE = 50
start = 0

while True:
    page = client.api.contacts.list(limit=PAGE_SIZE, start=start)
    contacts = page.get("contacts", {})
    if not contacts:
        break
    for c in contacts.values():
        process(c)
    start += PAGE_SIZE
```

---

## Next steps

→ [05 – Events Module](05-events-module.md)

