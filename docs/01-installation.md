# 01 – Installation & Setup

## Requirements

| Requirement | Minimum version |
|-------------|----------------|
| Python | 3.10 or later (3.11 / 3.12 recommended) |
| pip | 22+ |
| Runtime dependency | `requests >= 2.20` (auto-installed) |
| Optional | `PyYAML >= 6.0` (for OpenAPI spec parsing) |

---

## Installation

Install from PyPI:

```bash
pip install esauti
```

Install development/test extras (pytest, responses, freezegun):

```bash
pip install "esauti[dev]"
```

Install from source (editable mode):

```bash
git clone https://github.com/esauti/esauti-python
cd esauti-python
pip install -e ".[dev]"
```

---

## Verifying the installation

```python
from esauti import EsautiClient, EventType

client = EsautiClient(
    base_url="https://your-instance.esauti.com",
    token="test-token",
)

print(type(client.api))     # <class 'esauti.api.client.ApiClient'>
print(type(client.events))  # <class 'esauti.events.client.EventsClient'>
client.close()
```

---

## Environment variables (recommended)

Never hard-code credentials in source files. Use environment variables:

```bash
# .env (or your server / container environment)
ESAUTI_BASE_URL=https://your-instance.esauti.com
ESAUTI_TOKEN=your-bearer-token-here
ESAUTI_HMAC_SECRET=your-hmac-secret-here   # optional
```

Then in Python:

```python
import os
from esauti import EsautiClient

client = EsautiClient(
    base_url=os.environ["ESAUTI_BASE_URL"],
    token=os.environ["ESAUTI_TOKEN"],
    hmac_secret=os.environ.get("ESAUTI_HMAC_SECRET"),
)
```

> **Tip:** Use [python-dotenv](https://pypi.org/project/python-dotenv/) to load a `.env` file automatically:
>
> ```bash
> pip install python-dotenv
> ```
>
> ```python
> from dotenv import load_dotenv
> load_dotenv()
> ```

---

## Django / Flask integration

The SDK is framework-agnostic. A common pattern is to initialise the client once at application startup and reuse it:

```python
# myapp/esauti_client.py
import os
from esauti import EsautiClient

_client: EsautiClient | None = None

def get_client() -> EsautiClient:
    global _client
    if _client is None:
        _client = EsautiClient(
            base_url=os.environ["ESAUTI_BASE_URL"],
            token=os.environ["ESAUTI_TOKEN"],
            hmac_secret=os.environ.get("ESAUTI_HMAC_SECRET"),
        )
    return _client
```

> Keep one `EsautiClient` instance per process. It is **not** thread-unsafe but creating many instances wastes TCP connections.

---

## Next steps

→ Continue to [02 – Getting Started](02-getting-started.md)

