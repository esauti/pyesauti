"""
Example — calling normal OpenAPI endpoints.

Usage:
    ESAUTI_TOKEN=your_token python examples/call_api.py
"""
import os
from esauti import EsautiClient

BASE_URL = os.getenv("ESAUTI_BASE_URL", "https://mautic.example.com/api")
TOKEN = os.getenv("ESAUTI_TOKEN", "change-me")

client = EsautiClient(base_url=BASE_URL, token=TOKEN, debug=True)

# List contacts (first 5)
contacts = client.api.contacts.list(limit=5)
print("Contacts:", contacts)

# Create a contact
new_contact = client.api.contacts.create({
    "firstname": "Jane",
    "lastname": "Doe",
    "email": "jane@example.com",
})
print("Created:", new_contact)

client.close()
