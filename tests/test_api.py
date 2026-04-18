"""Tests — OpenAPI module request formatting."""
import pytest
from esauti.api.client import ApiClient
from esauti.transport import Response
from tests.conftest import MockTransport


@pytest.fixture
def api(mock_transport):
    mock_transport.set_responses(Response(200, {}, {"contacts": [], "total": 0}))
    return ApiClient(mock_transport, "https://example.com/api"), mock_transport


def test_list_contacts_url(api):
    client, transport = api
    client.contacts.list(limit=5)
    call = transport.calls[0]
    assert call["method"] == "GET"
    assert call["url"] == "https://example.com/api/contacts"
    assert call["params"] == {"limit": 5}


def test_get_contact_url():
    transport = MockTransport([Response(200, {}, {"contact": {"id": 1}})])
    client = ApiClient(transport, "https://example.com/api")
    client.contacts.get(1)
    call = transport.calls[0]
    assert call["url"] == "https://example.com/api/contacts/1"
    assert call["method"] == "GET"


def test_create_contact_url():
    transport = MockTransport([Response(200, {}, {"contact": {"id": 2}})])
    client = ApiClient(transport, "https://example.com/api")
    client.contacts.create({"firstname": "Jane", "email": "jane@example.com"})
    call = transport.calls[0]
    assert call["url"] == "https://example.com/api/contacts/new"
    assert call["method"] == "POST"
    assert call["json_body"]["email"] == "jane@example.com"


def test_update_contact_url():
    transport = MockTransport([Response(200, {}, {"contact": {"id": 2}})])
    client = ApiClient(transport, "https://example.com/api")
    client.contacts.update(2, {"lastname": "Doe"})
    call = transport.calls[0]
    assert call["url"] == "https://example.com/api/contacts/2/edit"
    assert call["method"] == "PATCH"


def test_delete_contact_url():
    transport = MockTransport([Response(200, {}, {"contact": {"id": 2}})])
    client = ApiClient(transport, "https://example.com/api")
    client.contacts.delete(2)
    call = transport.calls[0]
    assert call["url"] == "https://example.com/api/contacts/2/delete"
    assert call["method"] == "DELETE"


def test_generic_call():
    transport = MockTransport([Response(200, {}, {"campaigns": []})])
    client = ApiClient(transport, "https://example.com/api")
    client.call("GET", "/campaigns", params={"limit": 10})
    call = transport.calls[0]
    assert call["url"] == "https://example.com/api/campaigns"
    assert call["params"] == {"limit": 10}
