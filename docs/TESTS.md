# Test strategy

[Version française](TESTS.fr.md)

The backend suite validates the integration at three levels:

1. **Pure model and protocol tests** cover parsing, normalization, stock reconstruction, deletion semantics, storage migrations and PLOUD transport contracts without network access.
2. **Coordinator, image, service and WebSocket tests** cover incremental/full synchronization, transactional persistence, public event compatibility, entry-scoped dispatcher notifications for non-admin users, image cache lifecycle, authenticated views, diagnostics and the JSON inventory response.
3. **Home Assistant contract checks** run Ruff, Hassfest, strict Pyright, the unit suite and HACS validation.

All PLOC/PLOUD HTTP calls in unit tests use deterministic response/session doubles. Tests do not contact a real PLOC account or mutate a cellar.

## Test modules

| Module | Coverage |
|---|---|
| `test_entity_identity.py` | Stable device and entity identifiers per config entry |
| `test_entry_removal.py` | Removal of persistent data and image cache when a config entry is deleted; entry-session detachment on unload |
| `test_frontend.py` | Lovelace bundle registration, static path and YAML-mode behavior |
| `test_full_sync_regressions.py` | Full-snapshot recovery and full synchronization lifecycle regressions |
| `test_interval_regressions.py` | Validation and normalization of the current whole-hour synchronization interval |
| `test_translations.py` | Presence and consistency of Home Assistant translations |
| `test_auth.py` | Encrypted sign-in payload, PLOC account token, PLOUD activation, status-only HTTP diagnostics, response validation, oversized response handling and transport failures |
| `test_http.py` | Bounded streaming JSON reads, declared and actual size limits, malformed JSON and invalid limit configuration |
| `test_config_flow_validation.py` | Email validation before authentication |
| `test_config_flow.py` | Initial setup, acceptance of additional config entries, per-entry device identity, cookie-free temporary authentication sessions, cleanup, authentication errors, reauthentication and 1–24-hour interval validation |
| `test_language.py` | Automatic language selection and manual override precedence |
| `test_ploud_transport.py` | Sync/document endpoints, request signatures, timeouts, HTTP/network errors, malformed JSON and collection validation |
| `test_ploud.py` | PLOUD record parsing, identifiers, optional fields, Owner resolution, malformed records, 401/403 token-rejection detection, omitted collections in full snapshots, oversized sync responses and protection against logging cellar record contents |
| `test_ploud_payload_edges.py` | Malformed and partial PLOUD payload edge cases |
| `test_delta_regressions.py` | Partial-record merge, omitted versus cleared fields, deletions and full-snapshot semantics |
| `test_models.py` | Stock calculations, diagnostics, serialization and model integrity |
| `test_models_storage_edges.py` | Invalid storage fields, cross-reference integrity and serialization edge cases |
| `test_storage_migrations.py` | Migration of legacy cellar-storage schemas and normalization of UUIDs within stored cellar data |
| `test_coordinator.py` | Successful-sync event metadata and dispatcher notifications, persistence-before-notification ordering, verified persistence, incremental/full sync, recovery, rollback, aggregate-only stock diagnostics, sanitized failure logging and image-cache behavior |
| `test_coordinator_lifecycle.py` | Coordinator setup, refresh, cancellation, unload and lifecycle cleanup |
| `test_services.py` | Inventory filtering, stock diagnostics and response values |
| `test_service_contract.py` | Exact JSON response contract and frontend-facing compatibility |
| `test_integration_services.py` | Inventory service registration/dispatch through the executor, per-entry cookie-free HTTP session creation and unload detachment, config-entry setup/unload, loaded-entry validation, per-entry WebSocket subscriptions, empty notification payloads, non-admin-compatible command registration and unsubscribe cleanup |
| `test_sensor.py` | Sensor values, availability, stale timestamp attributes and entity creation |
| `test_button.py` | Differential/full synchronization button behavior and failure propagation |
| `test_images.py` | Image metadata, download/cache, replacement and deletion lifecycle |
| `test_images_edges.py` | Invalid metadata, unsupported documents, cache/reference reconciliation, corrupt and oversized cache rejection, recovery downloads, filesystem failures and image-error log redaction |
| `test_image_boundaries.py` | Image size and content-type boundaries |
| `test_image_lifecycle.py` | Image cache cleanup on config-entry lifecycle |
| `test_views.py` | Authenticated image endpoint, invalid document requests and executor-based cache lookup |
| `test_memory_stability.py` | Repeated inventory response construction on a synthetic cellar, with traced current/peak memory bounds to detect retained temporary payloads |

## Local execution

Run the main local Python checks from the repository root:

```sh
ruff check custom_components/ploc_cellar tests
PYTHONPATH=custom_components pytest -q --cov=ploc_cellar --cov-report=term-missing --cov-fail-under=95
pyright --project pyrightconfig.json
```

CI tests against the declared minimum Home Assistant version (2026.11.0) and
the latest stable release. The coverage threshold is 95% for the complete
integration package, not for each module. CI additionally runs the Home Assistant
version matrix, Hassfest, HACS where applicable, and frontend bundle provenance
validation. Tests should exercise meaningful behavior rather than add assertions
solely to execute lines.

## Scope and limitations

- The suite is deterministic and offline; it does not validate current external PLOC/PLOUD server availability or undocumented server behavior.
- Version-matrix CI and Hassfest provide compatibility checks, but do not replace installation testing on a real Home Assistant instance.
- Authentication tests verify request construction and response handling; they do not use real credentials or prove that PLOC accepts a particular account.
