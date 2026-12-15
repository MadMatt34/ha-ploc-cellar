# Technical documentation

[Version française](README.fr.md)

This directory contains implementation and maintenance documentation for the Ploc Cellar Home Assistant integration. The root README files are intended for installation, configuration and everyday use.

## Integration internals

| Document | Scope |
|---|---|
| [Architecture and lifecycle](ARCHITECTURE.md) / [français](ARCHITECTURE.fr.md) | Config entries, authentication boundaries, coordinator lifecycle, synchronization flow and persistent state |
| [Inventory algorithms](ALGORITHMS.md) / [français](ALGORITHMS.fr.md) | Stock reconstruction, diagnostics, synchronization and persistence invariants |
| [PLOUD field mapping](PLOUD_FIELD_MAPPING.md) / [français](PLOUD_FIELD_MAPPING.fr.md) | Source collections and fields mapped to the local model and inventory response |
| [Backend contract](BACKEND_CONTRACT.md) / [français](BACKEND_CONTRACT.fr.md) | Public inventory response, synchronization event and frontend WebSocket notification contract |
| [Lovelace frontend integration](FRONTEND.md) / [français](FRONTEND.fr.md) | Bundled JavaScript, resource registration and frontend distribution |
| [Compatibility and release policy](COMPATIBILITY_AND_RELEASES.md) / [français](COMPATIBILITY_AND_RELEASES.fr.md) | Supported versions, backend/frontend coordination and the single integration release process |
| [Development and validation](DEVELOPMENT.md) / [français](DEVELOPMENT.fr.md) | Development workflow, CI responsibilities and bundle generation |
| [Test strategy](TESTS.md) / [français](TESTS.fr.md) | Test layers, module coverage, local commands and validation limits |

## Contract and repository ownership

The backend repository is the source of truth for the distributed integration contract and its technical documentation:

- The backend implementation and the test in tests/test_service_contract.py define and verify the actual service response.
- BACKEND_CONTRACT.md and BACKEND_CONTRACT.fr.md document the public inventory response, synchronization event and frontend WebSocket notification contract.
- The private [ha-ploc-cellar-frontend](https://github.com/MadMatt34/ha-ploc-cellar-frontend) repository contains the Lovelace source, frontend tests and build process. Its TypeScript types and tests mirror the backend contract; they do not replace the backend implementation or contract documentation as the reference.

When a public response field or notification behavior changes, update the backend implementation, contract tests and both language versions of the contract documentation, then coordinate the corresponding frontend changes and rebuild the bundle. See [the compatibility and release policy](COMPATIBILITY_AND_RELEASES.md).

## Documentation ownership

- Keep user-facing setup and troubleshooting in the root README files.
- Keep protocol details, data semantics, algorithms, lifecycle and test procedures here.
- Keep the distributed contract documented in this repository; the private frontend repository mirrors it for frontend development.
- Every information document has English and French versions; keep both versions aligned.
