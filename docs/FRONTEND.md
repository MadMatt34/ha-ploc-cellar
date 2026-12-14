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
the integration repository. Its version is released together with the backend
integration so the card/backend contract cannot drift at installation time.
