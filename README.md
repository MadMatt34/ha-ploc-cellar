# Ploc Cellar - Home Assistant Integration

![HA Monitoring for Home Assistant](docs/banner.png)

[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Custom%20Integration-blue.svg)](https://www.home-assistant.io/)
[![Marketplace](https://img.shields.io/badge/Marketplace-Default-blue)](https://github.com/hacs/default)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)\
[![Latest Release](https://img.shields.io/github/v/release/MadMatt34/ha-ploc-cellar?color=green)](https://github.com/MadMatt34/ha-ploc-cellar/releases)
[![Validation](https://github.com/MadMatt34/ha-ploc-cellar/actions/workflows/validate.yaml/badge.svg)](https://github.com/MadMatt34/ha-ploc-cellar/actions/workflows/validate.yaml)
![Installs](https://img.shields.io/badge/dynamic/json?label=Installs&color=41BDF5&cacheSeconds=15600&url=https%3A%2F%2Fanalytics.home-assistant.io%2Fcustom_integrations.json&query=%24.ha_ploc_cellar.total)

[❗ README en français 🇫🇷 ❗](README.fr.md)

A custom Home Assistant integration that provides a **read-only** view of a [PLOC](https://www.ploc.co/) wine cellar synchronized through [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser).\
❤️🍷

> [!IMPORTANT]
> The Home Assistant dashboard (Lovelace frontend) is provided in a separate repository: [Ploc Cellar frontend](https://github.com/MadMatt34/ha-ploc-cellar-frontend).

---

## ⚡ Main features

- [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) remains the source of truth; the **integration is read-only** and does not send any cellar changes. All cellar creation and management operations must be performed from the [PLOC](https://www.ploc.co/) application.

- **Multiple** [PLOC](https://www.ploc.co/)/[PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) **accounts** are supported and remain independent from one another.

- After the initial full import, **synchronizations are incremental**.

- **Fourteen sensors** for inventory, racks and diagnostics.

- **Two buttons** on the Ploc Cellar device allow you to trigger a differential or full synchronization on demand.

- **Detailed inventory** is available on demand through the `ploc_cellar.get_inventory` action.

- Effective stock is reconstructed from movements and physically stored bottles. **Diagnostics** distinguish unlocated stock, negative movement balances and physical surplus. Unlocated stock does not prove that a bottle was removed without a declared outgoing movement; check this in the [PLOC](https://www.ploc.co/) application.

- Data is stored in **persistent local storage**.

- **Photos** are downloaded from referenced [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) records, cached locally and served through an authenticated Home Assistant endpoint. Modified records invalidate the cache; deleted or unreferenced records trigger cleanup of their associated images.

---

## 📋 Requirements

- [x] Home Assistant 2026.11.0 or newer.
- [x] Python 3.14.2 or newer, as required by Home Assistant 2026.11.0.
- [x] An account created with [PLOC](https://www.ploc.co/).
- [x] A wine cellar created and managed through the [PLOC](https://www.ploc.co/) application.
- [x] The cellar synchronized with [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser).

<!-- ha-marketplace:exclude-start -->
---

## 🧩 Installation

### - Option 1: Installation through the Marketplace (📌 recommended)

1. Open the **Ploc Cellar** integration in the Home Assistant **Marketplace**.\
   [![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=MadMatt34&repository=ha-ploc-cellar)
2. Click **Install**, then follow the integration's initial setup steps.

### - Option 2: Manual installation

1. Download the latest **Release** from this repository.
2. Copy the `ploc_cellar` folder into `/config/custom_components/`.
3. Restart Home Assistant so that the new integration is detected.
4. After restarting, go to **Settings** → **Devices & services**.\
   [![Open your Home Assistant instance and show your integrations.](https://my.home-assistant.io/badges/integrations.svg)](https://my.home-assistant.io/redirect/integrations/)
5. Click **Add integration** (bottom right).
6. Search for **Ploc Cellar**, select it, then follow the integration's initial setup steps.

<!-- ha-marketplace:exclude-end -->
---

## 🚀 First setup and accounts

Installation and setup are performed entirely through the Home Assistant graphical interface.

1. Enter the email address and password of your [PLOC](https://www.ploc.co/) account.\
   [<picture>
      <img src='docs/screenshots/install.png' alt='Installation' style="max-height: 250px; margin: auto;" />
   </picture>](docs/screenshots/install.png) \
   The [PLOC](https://www.ploc.co/) account is then authenticated, Home Assistant is identified in [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser), and the initial read-only synchronization starts.

> [!NOTE]
> The email address, password and session token are not retained in the config entry. The password is used only for setup or reauthentication.\
> When reauthentication is required, enter the credentials again (email/password); the device identifier is retained.

> [!NOTE]
> Additional accounts can be added as separate config entries; they remain isolated from one another.

---

## 🛡️ Storage and privacy

The [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) token and device identifier are stored for each config entry; [PLOC](https://www.ploc.co/) passwords and session tokens are not retained.\
Images remain in the entry's private cache and are accessible only to authenticated Home Assistant users.\
Debug logs may contain raw cellar data: anonymize them before sharing.

---

## ⚙️ Changing settings

You can change the settings at any time:

1. Go to **Settings** → **Devices & services** → **Ploc Cellar**.\
   [![Open your Home Assistant instance and show an integration.](https://my.home-assistant.io/badges/integration.svg)](https://my.home-assistant.io/redirect/integration/?domain=ploc_cellar)
2. Click the **CONFIGURE** button *(gear icon)*.
3. Adjust the settings as needed:\
   [<picture>
      <img src='docs/screenshots/options.png' alt='Options' style="max-height: 200px; margin: auto;" />
   </picture>](docs/screenshots/options.png)
   - **Synchronization interval:** from 1 to 24 hours; 6 hours by default.
   - **PLOUD response language:** Automatic, Français or English. Automatic selects French in French-speaking countries and English elsewhere; if no country is configured, Home Assistant's general language is used as a fallback. A manual selection takes precedence until you switch back to Automatic.\

---

## 📦 Provided entities, actions and events

Each config entry creates a separate **Ploc Cellar** device containing buttons, sensors and diagnostics.

### - ▶️ Synchronization buttons

- The **full synchronization** button requests a complete copy and rebuilds the local inventory.
- The **differential synchronization** button applies changes since the last successful synchronization.

[<picture>
   <img src='docs/screenshots/buttons.fr.png' alt='Buttons' style="max-height: 150px; margin: auto;" />
</picture>](docs/screenshots/buttons.fr.png)

> [!NOTE]
> The inventory remains available until the new synchronization has been validated and saved.

> [!TIP]
> Both buttons can be used in a script or automation with the standard `button.press` action.

### - 📊 Statistics and diagnostic sensors

The sensors cover bottles physically stored in the cellar, reconstructed stock, wine references in stock and physically present, rack count/capacity/availability, stock diagnostics and the last successful synchronization.

| Statistics | Diagnostics |
| :--: | :--: |
| ![Wine details](docs/screenshots/sensors.fr.png) | ![Wine details](docs/screenshots/diagnostics.fr.png) |

> [!NOTE]
> The last synchronization sensor retains its timestamp after a failure and sets its `stale` attribute to `true`; a successful synchronization resets it to `false`.

### - 🗃️ Inventory action

The `ploc_cellar.get_inventory` action requires `config_entry_id` and accepts the optional `search` and `color` filters.\
Search covers the wine name, winery, appellation, region, country, grape varieties, cuvée and comment.

```yaml
action: ploc_cellar.get_inventory
data:
  config_entry_id: 0123456789ABCDEFGHIJKLMNO
  search: bordeaux
  color: rouge
```

The response returns global totals and diagnostics, racks and positions, wines matching the search, `wine_diagnostics`, `stock_reconstruction_complete`, `stale` and `last_sync`.

> [!NOTE]
> The frontend repository's [backend contract](https://github.com/MadMatt34/ha-ploc-cellar-frontend/blob/main/docs/BACKEND_CONTRACT.md) describes the fields.\
> Filters do not modify global totals.

### - 📡 Synchronization notification event

After the new inventory has been validated, saved and activated, the integration emits the `ploc_cellar_sync_completed` event for automations.\
The event contains the config-entry ID, last synchronization date, trigger, actual synchronization type, IDs of modified objects and counters.

> [!IMPORTANT]
> No event is emitted if synchronization fails.

---

## 🖥️ Dashboard cards

The Home Assistant dashboard (Lovelace frontend) is provided in a separate repository: [Ploc Cellar frontend](https://github.com/MadMatt34/ha-ploc-cellar-frontend).\
It provides Overview, Inventory, Rack and Detail cards.\
[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=MadMatt34&repository=ha-ploc-cellar-frontend)

---

## 🏆 Integration quality

CI systematically checks strict typing, code quality and the full set of technical and functional tests on every change. The declared minimum Home Assistant version (2026.11.0) and the latest stable version are tested.\
A successful CI run does not replace a real installation test and does not validate the current availability of [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) services.

---

## 🚧 Limitations and known issues

- The backend integration relies on undocumented PLOUD interfaces whose behavior was reconstructed through independent technical research. These are not a public or officially supported API, and they may change or become incompatible at any time without notice.
- Synchronizing large cellars may cause a temporary increase in memory usage.
- The usefulness of the setting for selecting the PLOUD response language is not yet certain.

---

## 🛠️ Troubleshooting

- **Authentication fails:** check your [PLOC](https://www.ploc.co/) credentials and Home Assistant connectivity to [PLOC](https://www.ploc.co/)/[PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser).
- **Stock sensors show `unknown`:** movement-related values remain unavailable until a full synchronization has been validated; physical counters may still be available.
- **Last synchronization is stale:** a subsequent synchronization failed; the last validated inventory is retained. Check Home Assistant logs and trigger a new synchronization from the Ploc Cellar device.\
[![Open your Home Assistant instance and show your Home Assistant logs.](https://my.home-assistant.io/badges/logs.svg)](https://my.home-assistant.io/redirect/logs/)
- **Frontend cards do not refresh:** update the frontend and check that the card uses the same Ploc Cellar config entry.

**[Open an issue on GitHub](https://github.com/MadMatt34/ha-ploc-cellar/issues/new):**\
💡 To suggest features or improvements, please provide as much detail as possible.\
🐛 To report a problem, include the Home Assistant and integration versions, relevant logs and reproduction steps. Never publish a password or access token. Debug logs may contain raw cellar data: anonymize them before sharing.

---

## 🗑️ Removing the integration

To remove the integration from Home Assistant:

1. Go to **Settings → Devices & services** and select the **Ploc Cellar** integration card.\
   [![Open your Home Assistant instance and show an integration.](https://my.home-assistant.io/badges/integration.svg)](https://my.home-assistant.io/redirect/integration/?domain=ploc_cellar)
2. In the device list, point to the instance you want to remove.
3. Next to this entry, open the three-dot menu ⋮ and select **Delete**.

---

## 🌐 Supported languages

🇬🇧 English • 🇫🇷 Français

---

## ❤️ Support this project

Find this integration useful? Add a ⭐ to the project on GitHub!

---

## 🧪 Future improvements and releases

- Support different rack layouts, not just grid layouts.
- Provide statistics for each rack.
- Allow bottles to be consumed from Home Assistant (stock removal).
- Provide anonymized diagnostic data.
- Other ideas? Feel free to suggest them...

---

## 📚 Additional technical documentation

- [Technical documentation index](docs/README.md)
- [Backend architecture and lifecycle](docs/ARCHITECTURE.md)
- [Inventory algorithms](docs/ALGORITHMS.md)
- [PLOUD field mapping](docs/PLOUD_FIELD_MAPPING.md)
- [Test strategy](docs/TESTS.md)
- [Backend/frontend compatibility and release policy](https://github.com/MadMatt34/ha-ploc-cellar-frontend/blob/main/docs/COMPATIBILITY_AND_RELEASES.md)

---

## ⚖️ License

This project is distributed under the **MIT License**; see the [LICENSE](LICENSE) file for details.

---

## ⚠️ Disclaimer

*Ploc Cellar Cards is an independent frontend for Home Assistant. It is not affiliated with [PLOC](https://www.ploc.co) or [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser), nor is it endorsed or supported by these services.*

*The backend integration relies on undocumented PLOUD interfaces whose behavior was reconstructed through independent technical research. These are not a public or officially supported API, and they may change or become incompatible at any time without notice. PLOC was contacted regarding this work and the possible existence of an official interface, but no response had been received at the time of writing.*

*The frontend cards communicate only with the Home Assistant backend integration and never contact PLOUD directly.*
