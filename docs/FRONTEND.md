# Frontend integration

The Ploc Cellar dashboard cards are shipped with the backend integration as a
single JavaScript module:

- File: `custom_components/ploc_cellar/www/ploc-cellar-card.js`
- Resource URL: `/ploc_cellar/ploc-cellar-card.js`
- Resource type: `module`

On startup, the integration registers the static path and creates the Lovelace
resource in storage mode. Registration is idempotent: an existing resource with
the same URL is reused and its type is corrected if necessary. The resource is
global to the Home Assistant Lovelace installation, not tied to an individual
config entry, so unloading one cellar entry does not remove a resource still
used by dashboards.

When Lovelace resources are configured in YAML mode, Home Assistant exposes a
read-only resource collection. The integration therefore logs a warning rather
than mutating internal Lovelace state. Add this entry to the Lovelace
`resources:` list in that mode:

```yaml
resources:
  - url: /ploc_cellar/ploc-cellar-card.js
    type: module
```

The JavaScript bundle is generated from the frontend project and committed to
the integration repository. The bundled artifact currently corresponds to
frontend version `0.16.15`, from frontend commit
[`557d79b15111bab9506b144b929b208effbb4a5f`](https://github.com/MadMatt34/ha-ploc-cellar-frontend/commit/557d79b15111bab9506b144b929b208effbb4a5f).
The validation workflow checks out that immutable frontend commit and compares
its `dist/ploc-cellar-card.js` byte-for-byte with the integration's bundled
file. Updating the frontend bundle therefore also requires deliberately
updating the pinned source commit in `.github/workflows/validate.yaml`.

The bundle version is released together with the backend integration so the
card/backend contract cannot drift at installation time.
