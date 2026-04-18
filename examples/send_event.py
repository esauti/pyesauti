"""
Example — sending an event via events.send().

Usage:
    ESAUTI_TOKEN=your_token python examples/send_event.py
"""
import os
from esauti import EsautiClient
from esauti.events import EventType

BASE_URL = os.getenv("ESAUTI_BASE_URL", "https://mautic.example.com")
TOKEN = os.getenv("ESAUTI_TOKEN", "change-me")

client = EsautiClient(base_url=BASE_URL, token=TOKEN)

receipt = client.events.send(
    EventType["CUSTOMER_CREATED"],
    identity={
        "id": "cus_001",
        "email": "alice@example.com",
    },
    data={
        "status": "active",
    },
    source="my-app",
)
print("Receipt:", receipt)

client.close()
