"""Tests — authentication providers."""
import hashlib
import hmac as _hmac
import time

from esauti.auth import BearerAuth, HmacAuth, CompositeAuth, ApiKeyAuth


def test_bearer_auth_header():
    auth = BearerAuth("my-token")
    headers = auth.sign("GET", "/contacts", "", {})
    assert headers["Authorization"] == "Bearer my-token"


def test_api_key_auth_header():
    auth = ApiKeyAuth("k123")
    headers = auth.sign("GET", "/contacts", "", {})
    assert headers["X-eSauti-Api-Key"] == "k123"


def test_hmac_signature_correctness():
    secret = "super-secret"
    auth = HmacAuth(secret)
    method, path, body = "POST", "/api/integrations/events", '{"type":"order.created"}'

    headers = auth.sign(method, path, body, {})
    assert "X-eSauti-Timestamp" in headers
    assert "X-eSauti-Signature" in headers
    sig = headers["X-eSauti-Signature"]
    assert sig.startswith("sha256=")

    # Verify manually
    ts = headers["X-eSauti-Timestamp"]
    base = "\n".join([method.upper(), path, ts, body])
    expected = _hmac.new(secret.encode(), base.encode(), hashlib.sha256).hexdigest()
    assert sig == f"sha256={expected}"


def test_hmac_verify_utility():
    secret = "secret"
    method, path, body = "POST", "/events", '{}'
    ts = str(int(time.time()))
    base = "\n".join([method.upper(), path, ts, body])
    sig = "sha256=" + _hmac.new(secret.encode(), base.encode(), hashlib.sha256).hexdigest()

    assert HmacAuth.verify(secret, method, path, ts, body, sig)
    assert not HmacAuth.verify(secret, method, path, ts, body, "sha256=badhash")


def test_composite_auth_merges_headers():
    auth = CompositeAuth(BearerAuth("tok"), HmacAuth("sec"))
    headers = auth.sign("POST", "/path", "body", {})
    assert "Authorization" in headers
    assert "X-eSauti-Signature" in headers
    assert "X-eSauti-Timestamp" in headers
