"""
Example — enabling HMAC signing for events.

Usage:
    ESAUTI_TOKEN=your_token ESAUTI_HMAC_SECRET=secret python examples/hmac_signing.py
"""
import os
from esauti import EsautiClient

BASE_URL = os.getenv("ESAUTI_BASE_URL", "https://mautic.example.com")
TOKEN = os.getenv("ESAUTI_TOKEN", "change-me")
HMAC_SECRET = os.getenv("ESAUTI_HMAC_SECRET", "my-hmac-secret")

# Pass hmac_secret to enable HMAC signing on every event send
client = EsautiClient(
    base_url=BASE_URL,
    token=TOKEN,
    hmac_secret=HMAC_SECRET,
    debug=True,  # logs X-eSauti-Signature: [REDACTED]
)

receipt = client.events.send(
    "order.created",
    customer={"id": "cus_456", "email": "bob@example.com"},
    entity={"type": "order", "id": "ord_789"},
    data={
        "value": 149.99,
        "currency": "USD",
    },
    source="shopify",
)
print("Receipt:", receipt)

client.close()
