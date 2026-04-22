# 09 – Logging

The SDK includes a built-in logging layer. By default all log output goes to Python's standard `logging` module under the `esauti` logger name.

---

## Enable debug logging

Pass `debug=True` when creating the client:

```python
client = EsautiClient(
    base_url="...",
    token="...",
    debug=True,
)
```

When enabled, the SDK logs:

- HTTP method, URL, and query parameters for every request
- Request headers (sensitive values redacted automatically)
- Request body (JSON)
- HTTP status code for every response
- Response body (JSON)
- Retry attempts and backoff delays

---

## Configuring Python's logging module

The SDK uses the logger named `"esauti"`. Wire it into your application's logging configuration:

```python
import logging

# Basic setup — print DEBUG and above to stdout
logging.basicConfig(level=logging.DEBUG)

# Or configure only the esauti logger
logging.getLogger("esauti").setLevel(logging.DEBUG)
```

### Django example

```python
# settings.py
LOGGING = {
    "version": 1,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
    },
    "loggers": {
        "esauti": {
            "handlers": ["console"],
            "level": "DEBUG",   # change to "WARNING" in production
            "propagate": False,
        },
    },
}
```

### Production recommendation

In production set the level to `WARNING` or `ERROR` to suppress per-request noise:

```python
import logging
logging.getLogger("esauti").setLevel(logging.WARNING)
```

---

## PII redaction

When `redact_pii=True` is passed, the SDK masks email addresses and phone numbers in log output:

```python
client = EsautiClient(
    base_url="...",
    token="...",
    debug=True,
    redact_pii=True,
)
```

Example log output without redaction:

```
esauti DEBUG POST https://... body={"customer": {"email": "alice@example.com"}}
```

With `redact_pii=True`:

```
esauti DEBUG POST https://... body={"customer": {"email": "a***@***.com"}}
```

### Always-redacted values

The following values are **always** masked regardless of the `redact_pii` setting:

| Header / field | Redacted to |
|----------------|-------------|
| `Authorization` header value | `Bearer [REDACTED]` |
| `X-eSauti-Signature` header value | `sha256=[REDACTED]` |
| `X-eSauti-Api-Key` header value | `[REDACTED]` |

---

## Log levels used by the SDK

| Level | What is logged |
|-------|---------------|
| `DEBUG` | All requests, responses, bodies, retry attempts |
| `INFO` | Dead-letter writes, successful event receipts |
| `WARNING` | Retry attempt notifications |
| `ERROR` | Final failures after all retries exhausted |

---

## Next steps

→ [10 – Advanced](10-advanced.md)

