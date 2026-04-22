# 03 – Authentication

The SDK supports three authentication strategies, all configured through constructor parameters of `EsautiClient`.

---

## Bearer Token (recommended)

Pass a bearer token via the `token` parameter. The SDK adds:

```
Authorization: Bearer <token>
```

to **every** outgoing request (both REST API and event calls).

```python
from esauti import EsautiClient

client = EsautiClient(
    base_url="https://your-instance.esauti.com",
    token="eyJhbGciOiJSUzI1NiJ9...",
)
```

---

## API Key

If your eSauti instance uses API key authentication instead of Bearer tokens, use the `api_key` parameter. The SDK adds:

```
X-eSauti-Api-Key: <key>
```

```python
client = EsautiClient(
    base_url="https://your-instance.esauti.com",
    api_key="ak_live_abc123",
)
```

> `token` and `api_key` are mutually exclusive. If both are provided, `token` takes precedence.

---

## HMAC Signing (event injection only)

HMAC signing provides tamper-proof authentication for event POST requests. It adds two additional headers:

| Header | Value |
|--------|-------|
| `X-eSauti-Timestamp` | Unix timestamp (seconds) |
| `X-eSauti-Signature` | `sha256=<hex-digest>` |

Enable HMAC by passing `hmac_secret`:

```python
client = EsautiClient(
    base_url="https://your-instance.esauti.com",
    token="YOUR_TOKEN",          # Bearer for REST API calls
    hmac_secret="s3cr3t_key",    # HMAC for event injection only
)
```

> HMAC signing is applied **only** to event injection requests, not to REST API calls.

### Signature algorithm

The signature is computed over the following base string:

```
METHOD\nPATH\nTIMESTAMP\nBODY_JSON
```

Example base string for an event POST:

```
POST
/v1/inbound/event
1713561600
{"id":"evt_...","type":"order.completed",...}
```

The SDK computes `HMAC-SHA256(secret, base_string)` and sends it as `sha256=<hex>`.

### Verifying an inbound HMAC signature

Use the static `HmacAuth.verify()` utility to verify a signature received from eSauti:

```python
from esauti.auth import HmacAuth

is_valid = HmacAuth.verify(
    secret="s3cr3t_key",
    method="POST",
    path="/v1/inbound/event",
    timestamp=request.headers["X-eSauti-Timestamp"],
    body=request.body,          # raw bytes or str
    signature=request.headers["X-eSauti-Signature"],
)

if not is_valid:
    raise PermissionError("Invalid signature")
```

---

## Composite Auth (advanced)

The SDK builds a `CompositeAuth` internally when multiple auth providers are configured. You can also compose auth providers manually:

```python
from esauti.auth import BearerAuth, HmacAuth, CompositeAuth
from esauti.transport import RequestsTransport
from esauti.retry import RetryPolicy

auth = CompositeAuth(
    BearerAuth("my-token"),
    HmacAuth("my-secret"),
)

transport = RequestsTransport(auth=auth, timeout=30, retry_policy=RetryPolicy())
```

---

## Auth provider reference

| Class | Header(s) added | When to use |
|-------|----------------|-------------|
| `BearerAuth(token)` | `Authorization: Bearer <token>` | Standard Bearer token auth |
| `ApiKeyAuth(api_key)` | `X-eSauti-Api-Key: <key>` | API key auth |
| `HmacAuth(secret)` | `X-eSauti-Timestamp`, `X-eSauti-Signature` | Tamper-proof event signing |
| `CompositeAuth(*providers)` | All headers from all providers | Combine multiple auth strategies |

---

## Next steps

→ [04 – REST API Module](04-api-module.md)

