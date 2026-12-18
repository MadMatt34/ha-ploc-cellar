# Lovelace frontend integration

[Version française](FRONTEND.fr.md)

The Ploc Cellar Lovelace cards are bundled with the Home Assistant integration. No separate frontend repository or external JavaScript resource needs to be installed.

## Distributed file

- File: `custom_components/ploc_cellar/www/ploc-cellar-card.js`
- Resource URL: `/ploc_cellar/ploc-cellar-card.js`
- Lovelace resource type: `module`

At startup, the integration registers the static path and, when Lovelace is in storage mode, creates the Lovelace resource. Registration is idempotent: an existing resource with the same URL is reused and its type is corrected if necessary. The resource is global to the Lovelace installation rather than tied to one config entry, so unloading one cellar does not remove a resource still used by other dashboards.

## YAML mode

When Lovelace resources are configured in YAML, Home Assistant exposes a read-only collection. The integration does not mutate Lovelace's internal state and logs a warning instead. Add this entry to the Lovelace `resources:` list:

```yaml
resources:
  - url: /ploc_cellar/ploc-cellar-card.js
    type: module
```

## Bundle source and provenance

The TypeScript sources, tests and build configuration are maintained in the public [ha-ploc-cellar-frontend](https://github.com/MadMatt34/ha-ploc-cellar-frontend) repository. The compiled bundle is copied into the backend repository, which is the repository distributed to Home Assistant users. The frontend source is publicly accessible and can be inspected and rebuilt independently.

The currently bundled artifact corresponds to frontend version `0.16.15`, from immutable commit [`557d79b15111bab9506b144b929b208effbb4a5f`](https://github.com/MadMatt34/ha-ploc-cellar-frontend/commit/557d79b15111bab9506b144b929b208effbb4a5f).

The [`.github/workflows/validate.yaml`](../.github/workflows/validate.yaml) workflow checks out that exact public commit without a token or repository secret, then compares its `dist/ploc-cellar-card.js` with the backend bundle using `cmp`. The comparison is byte-for-byte and verifies that the distributed artifact matches the declared source commit. Pinning the full commit SHA keeps this check reproducible.

After every frontend change:
1. Build and test the frontend from the public repository.
2. Copy the generated bundle to `custom_components/ploc_cellar/www/ploc-cellar-card.js`.
3. Update the full pinned frontend commit SHA in the backend workflow and the provenance information in this document.
4. Verify that backend CI passes the provenance comparison.

No GitHub Actions secret or private repository permission is required to check out or validate the frontend source.

## Release

The frontend bundle is released with the backend in a single integration release. Do not create a separate frontend release for users or ask them to install a Lovelace resource from the frontend repository.

The complete release procedure is in [COMPATIBILITY_AND_RELEASES.md](COMPATIBILITY_AND_RELEASES.md), and development commands are in [DEVELOPMENT.md](DEVELOPMENT.md).
