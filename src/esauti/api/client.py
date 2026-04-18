"""eSauti Python SDK — OpenAPI-backed REST API client."""
from __future__ import annotations
from typing import Any

from ..exceptions import ApiError
from ..transport import HttpTransport


class _Resource:
    def __init__(self, client: "ApiClient", resource: str) -> None:
        self._client = client
        self._resource = resource

    def _url(self, *parts: str) -> str:
        segs = [self._client._base_url.rstrip("/"), self._resource]
        segs.extend(str(p) for p in parts)
        return "/".join(segs)

    def list(self, **params: Any) -> dict[str, Any]:
        """GET /{resource}"""
        return self._client._get(self._url(), params=params or None)

    def get(self, resource_id: int | str, **params: Any) -> dict[str, Any]:
        """GET /{resource}/{id}"""
        return self._client._get(self._url(str(resource_id)), params=params or None)

    def create(self, body: dict[str, Any]) -> dict[str, Any]:
        """POST /{resource}/new"""
        return self._client._post(self._url("new"), body)

    def update(self, resource_id: int | str, body: dict[str, Any], method: str = "PATCH") -> dict[str, Any]:
        """PATCH /{resource}/{id}/edit"""
        return self._client._request(method, self._url(str(resource_id), "edit"), body=body)

    def delete(self, resource_id: int | str) -> dict[str, Any]:
        """DELETE /{resource}/{id}/delete"""
        return self._client._delete(self._url(str(resource_id), "delete"))


class ContactsResource(_Resource):
    def __init__(self, client: "ApiClient") -> None:
        super().__init__(client, "contacts")

    def add_utm(self, contact_id: int | str, body: dict[str, Any]) -> dict[str, Any]:
        return self._client._post(self._url(str(contact_id), "utm", "add"), body)

    def remove_utm(self, contact_id: int | str, utm_id: int | str) -> dict[str, Any]:
        return self._client._request("DELETE", self._url(str(contact_id), "utm", str(utm_id), "remove"))

    def segments(self, contact_id: int | str) -> dict[str, Any]:
        return self._client._get(self._url(str(contact_id), "segments"))

    def campaigns(self, contact_id: int | str) -> dict[str, Any]:
        return self._client._get(self._url(str(contact_id), "campaigns"))

    def notes(self, contact_id: int | str) -> dict[str, Any]:
        return self._client._get(self._url(str(contact_id), "notes"))

    def dnc(self, contact_id: int | str, channel: str, reason: int = 3, comments: str = "") -> dict[str, Any]:
        return self._client._post(
            self._url(str(contact_id), "dnc", channel, "add"),
            {"reason": reason, "comments": comments},
        )


class FieldsResource(_Resource):
    """Contact Fields (/fields/contact) and Company Fields (/fields/company)."""

    def __init__(self, client: "ApiClient", object_type: str = "contact") -> None:
        super().__init__(client, f"fields/{object_type}")


class ApiClient:
    """
    Unified REST API client backed by the OpenAPI spec.

    Exposes typed resource sub-clients:
        client.api.contacts
        client.api.campaigns
        client.api.categories
        client.api.assets
        client.api.forms
        client.api.notifications
        client.api.point_groups
        client.api.reports
        client.api.sms
        client.api.fields          (contact fields)
        client.api.company_fields  (company fields)
    """

    def __init__(self, transport: HttpTransport, base_url: str) -> None:
        self._transport = transport
        self._base_url = base_url.rstrip("/")

        # Resource sub-clients
        self.contacts = ContactsResource(self)
        self.campaigns = _Resource(self, "campaigns")
        self.categories = _Resource(self, "categories")
        self.assets = _Resource(self, "assets")
        self.forms = _Resource(self, "forms")
        self.notifications = _Resource(self, "notifications")
        self.point_groups = _Resource(self, "pointgroups")
        self.reports = _Resource(self, "reports")
        self.sms = _Resource(self, "smses")
        self.fields = FieldsResource(self, "contact")
        self.company_fields = FieldsResource(self, "company")

    # ── low-level helpers ────────────────────────────────────────────────
    def _request(
        self,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        resp = self._transport.request(
            method,
            url,
            headers={"Accept": "application/json"},
            params=params,
            json_body=body,
        )
        return resp.body

    def _get(self, url: str, params=None) -> dict[str, Any]:
        return self._request("GET", url, params=params)

    def _post(self, url: str, body: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", url, body=body)

    def _delete(self, url: str) -> dict[str, Any]:
        return self._request("DELETE", url)

    def call(self, method: str, path: str, *, params=None, body=None) -> dict[str, Any]:
        """Generic low-level call for any endpoint."""
        url = self._base_url + "/" + path.lstrip("/")
        return self._request(method, url, params=params, body=body)
