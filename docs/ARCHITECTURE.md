# Backend architecture and lifecycle

[Version française](ARCHITECTURE.fr.md)

This document describes the integration's internal boundaries and runtime lifecycle. User setup instructions are in the root [README](../README.md) and [French README](../README.fr.md).

## Component boundaries

The integration is a read-only Home Assistant client for PLOC/PLOUD. PLOUD remains the source of truth.

- `auth.py` handles PLOC sign-in and PLOUD activation.
- `ploud.py` implements PLOUD transport, request signing, response validation and conversion of source records.
- `models.py` defines the local inventory model and its serialization/integrity rules.
- `coordinator.py` owns synchronization, candidate-state construction, persistence and publication of successful updates.
- `sensor.py` and `button.py` expose summary entities and manual synchronization controls.
- `views.py` serves cached wine images through an authenticated Home Assistant endpoint.
- `services.yaml` and the service registration expose the response action `ploc_cellar.get_inventory`.
- `types.py` centralizes shared typed structures; `const.py` owns integration constants.

Frontend sources are maintained in a separate public repository, while the compiled cards are distributed with this integration. They communicate with the backend through Home Assistant and do not call PLOC or PLOUD directly. The public service and notification contract is documented in [BACKEND_CONTRACT.md](BACKEND_CONTRACT.md), the authoritative reference in this repository.

## Configuration-entry isolation

Each config entry owns its account activation data, coordinator, persistent inventory, synchronization cursor and private image cache. Multiple entries are supported; state must never leak between accounts.

The PLOUD access token and generated device UUID are retained in the Home Assistant config entry. The PLOC password and short-lived PLOC session token are not persisted. Reauthentication renews the PLOUD activation token while retaining the PLOUD device UUID stored in the config entry. PLOUD token rejection is recognized for HTTP 401 responses and HTTP 403 responses carrying error code `10` or `20`, allowing the config-entry reauthentication flow to handle both current and legacy rejection responses.

Each loaded config entry creates and owns a separate Home Assistant-managed HTTP session with a `DummyCookieJar`; sessions do not share cookies, and the PLOUD protocol continues to authenticate each request explicitly. Home Assistant automatically detaches managed sessions on shutdown and config-entry unload; the integration also explicitly detaches its persistent session after a successful platform unload or setup failure. Initial authentication and reauthentication use separate short-lived cookie-free sessions that are detached immediately after the operation. The shared Home Assistant connector still provides the platform's standard TLS and connection management; only the session and cookie state are isolated.

## Authentication boundary

The integration performs these operations during setup:

1. Sign in to the PLOC account through the PLOC authentication endpoint.
2. Use the resulting session token to activate PLOUD for the Home Assistant application.
3. validate the activation response and extract the PLOUD access token.
4. Generate a device UUID for this config entry and persist the activation data.
5. Start the first read-only synchronization.

The concrete endpoints and private request/signature details are intentionally treated as implementation details: the upstream interfaces are undocumented and may change. Do not describe them as a supported public API. The authoritative implementation is in `auth.py`, `ploud.py` and `const.py`.

## HTTP response handling and diagnostics

External JSON responses are read incrementally through the bounded reader in `http.py`. Authentication and PLOUD activation responses are limited to 1 MiB; PLOUD synchronization responses are limited to 32 MiB; PLOUD document-authentication error bodies are limited to 1 MiB. The reader checks a valid `Content-Length` when available and also enforces the limit while streaming, so a missing or inaccurate header cannot bypass the bound. Oversized or malformed responses follow the existing authentication/transport error paths rather than being accepted as partial data.

Diagnostic logging avoids dumping complete PLOUD records or individual cellar values. Synchronization and stock diagnostics retain aggregate counts and status information instead of wine names, record identifiers or per-wine stock calculations. This reduces exposure in logs but is not a guarantee that every operational log entry is free of sensitive context; review and redact logs before sharing them.

Authentication diagnostics contain only the operation and HTTP status; request URLs, response bodies, response-provided messages, credentials, headers and raw transport exception text are excluded. Coordinator failures retain only a controlled error category and exception type, without exception messages or tracebacks that could contain server-controlled record identifiers. This is an integration logging policy; Home Assistant, aiohttp or other platform components may still emit their own transport diagnostics at their configured log levels.

## Synchronization lifecycle

A coordinator refresh can be initiated by the configured interval, the differential-sync button, or the full-sync button.

The polling interval is configured in whole hours, from 1 to 24 hours (6 hours by default). Only the `scan_interval_hours` option is read. Older minute-based `scan_interval` values are ignored and are not converted; when the hour-based option is absent or invalid, the six-hour default is used.

- Differential synchronization requests changes since the persisted PLOUD cursor.
- Full synchronization requests a complete snapshot and rebuilds the candidate inventory.
- A recovery full snapshot may be requested when a delta cannot be safely resolved against the local reference data.
- Changes are applied to a candidate model. Validation and persistent storage must succeed before the active in-memory inventory and cursor are replaced.
- A failed request, invalid payload or failed persistence must not publish a partially updated inventory or advance the active cursor.
- The last successfully committed inventory remains available after a later synchronization failure and is exposed as stale.

The exact merge rules, deletion handling, cursor semantics, stock reconstruction and cache lifecycle are specified in [ALGORITHMS.md](ALGORITHMS.md).

## Successful-update notifications

After a candidate inventory has been validated, persisted and committed, the integration:

- updates the coordinator's active data;
- emits the public `ploc_cellar_sync_completed` event for administrator automations;
- notifies entry-scoped frontend subscribers through the `ploc_cellar/subscribe_sync` WebSocket command.

The public event contains synchronization metadata and effective object-ID changes. The frontend subscription notification is deliberately empty and acts only as an invalidation signal; the card then calls `ploc_cellar.get_inventory`.

Home Assistant restricts custom-event subscriptions to administrators, so the frontend uses the dedicated authenticated WebSocket command rather than the public event. The payload, fields and lifecycle guarantees are defined in [BACKEND_CONTRACT.md](BACKEND_CONTRACT.md).

## Inventory and image storage

The inventory snapshot and its matching synchronization cursor are stored using Home Assistant's persistent Store. The image cache is separate, private to the config entry and served only through an authenticated endpoint. Image synchronization reconciles it against the current Wine `im`/`ci` references; cached files are validated for regular-file status, format signature and the 3 MiB size limit both before reuse and before serving.

Image downloads are best-effort and must not cause a valid inventory synchronization to fail. A document update changes the served image URL so clients can invalidate an existing browser object URL. Removing a config entry removes its inventory and image cache.

Cached-image lookup performs synchronous filesystem checks and directory scans. Async callers must dispatch these operations through Home Assistant's executor. The image synchronization path offloads each cache lookup, the authenticated image view offloads its safe-path lookup, and the `ploc_cellar.get_inventory` service dispatches the complete response-building operation once. This keeps filesystem access and response construction off the event loop while preserving the synchronous helper interfaces and avoiding one executor dispatch per wine image.

See [PLOUD_FIELD_MAPPING.md](PLOUD_FIELD_MAPPING.md) for source-to-model mapping and [ALGORITHMS.md](ALGORITHMS.md) for persistence and image lifecycle details.

## Maintenance invariants

- Never send cellar mutations to PLOUD.
- Keep config-entry data, inventory, cursors and caches isolated.
- Never advance the committed cursor before the matching inventory snapshot is persisted.
- Do not notify consumers before a successful commit.
- Preserve unresolved physical positions in physical totals; do not silently convert them into empty positions.
- Treat incomplete movement history as incomplete data, not as a zero stock.
- Keep the backend response contract synchronized with the frontend types, compile-time assertions and contract tests.
