# Changelog

All notable changes to the eSauti Python SDK will be documented here.

## [0.1.0] — 2026-04-17

### Added
- `EsautiClient` unified entrypoint with `client.api` and `client.events`
- `HttpTransport` abstraction backed by `requests`
- `BearerAuth`, `HmacAuth`, `CompositeAuth` pluggable auth providers
- OpenAPI module for Contacts, Campaigns, Categories, Assets, Fields, Forms,
  Notifications, PointGroups, Reports, SMS, and Inbound resources
- Events module driven by `registry.json` — 225 canonical event types
- `EventType` enum auto-generated from registry
- Event envelope builder with required-field validation
- Retry policy: exponential backoff + jitter on 408/429/5xx and network errors
- Idempotency-Key header on every event send
- Dead-letter sink writing failed envelopes to `deadletter/events.jsonl`
- Debug logging with Authorization / signature / PII redaction
- Full pytest test suite
- Usage examples in `examples/`

