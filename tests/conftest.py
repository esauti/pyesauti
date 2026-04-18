"""Shared pytest fixtures."""
import pytest
from esauti.transport import HttpTransport, Response


class MockTransport(HttpTransport):
    """Configurable in-memory transport for tests."""

    def __init__(self, responses=None):
        self.calls = []
        self._responses = list(responses or [])
        self._default = Response(200, {}, {})

    def set_responses(self, *responses):
        self._responses = list(responses)

    def request(self, method, url, *, headers=None, params=None, json_body=None):
        self.calls.append({
            "method": method,
            "url": url,
            "headers": headers or {},
            "params": params,
            "json_body": json_body,
        })
        if self._responses:
            r = self._responses.pop(0)
            if isinstance(r, Exception):
                raise r
            return r
        return self._default


@pytest.fixture
def mock_transport():
    return MockTransport()
