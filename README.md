# Magic Cards Popup

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![Validate](https://github.com/filipjurik/magic-cards-popup/actions/workflows/validate.yml/badge.svg)](https://github.com/filipjurik/magic-cards-popup/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A small companion integration for the **[Magic Cards](https://github.com/filipjurik/magic-cards)** dashboard card. It adds:

- the services **`magic_cards_popup.open`** and **`magic_cards_popup.close`**, so you can open and close Magic Cards popups from **automations, scripts and scenes**,
- a **registry of browsers / devices** that loaded the card, so the card editor can offer them in the *allowed devices* list of a popup.

The popup feature of the card itself works without this integration (opening from the card, from another card with `fire-dom-event`, or from JavaScript). You only need the integration for services and for the device list.

## Screenshots

The popup card in the editor, with its settings (content, size, position, animation, loading, backdrop and closing, look):

![Popup card editor](docs/images/popup-editor.png)

A popup opened on the dashboard (a Magic Cards design shown in the popup window):

![A popup on the dashboard](docs/images/popup-result.png)

## How it works

The services only fire events on the Home Assistant event bus (`magic_cards_popup_open`, `magic_cards_popup_close`). The Magic Cards frontend (`magic-cards-popup.js`, loaded together with `magic-cards.js`) listens for them in every open browser and shows or closes the popup there. Because of this a popup is shown in dashboards that are **currently open in a browser**.

## Requirements

- Home Assistant
- The [Magic Cards](https://github.com/filipjurik/magic-cards) card installed as a dashboard resource

## Installation

### HACS (custom repository)

1. Open **HACS** → menu (three dots) → **Custom repositories**.
2. Paste `https://github.com/filipjurik/magic-cards-popup`, choose the type **Integration** and click **Add**.
3. Find **Magic Cards Popup** in HACS and click **Download**.
4. Add the following to `configuration.yaml`:

   ```yaml
   magic_cards_popup:
   ```

5. Restart Home Assistant.

### Manual installation

1. Copy the folder `custom_components/magic_cards_popup` into `/config/custom_components/`.
2. Add `magic_cards_popup:` to `configuration.yaml` and restart Home Assistant.

## Services

### `magic_cards_popup.open`

Opens a popup in the connected dashboards.

| Field | Description |
| --- | --- |
| `id` | ID (name) of a popup – a Magic Cards card with *This card is a popup* turned on, or a `custom:magic-cards-popup` card. Leave empty when you pass `card` / `dashboard` / `url` directly. |
| `users` | Only open it for these Home Assistant users (names or IDs). Empty = everyone. |
| `browser_id` | Only open it in this browser / device. |
| `title`, `width`, `height`, `position`, `animation`, `duration`, `auto_close` | Optional overrides of the popup options. |

Any other popup option (`card`, `dashboard`, `url`, `backdrop_blur`, …) can be added in YAML mode and is passed to the popup as it is. See the [popup documentation](https://github.com/filipjurik/magic-cards/blob/main/docs/popup.md) for the full list.

```yaml
action: magic_cards_popup.open
data:
  id: kitchen
  users: ["Jan"]
  browser_id: kitchen-tablet
```

### `magic_cards_popup.close`

Closes the top popup, or all of them.

| Field | Description |
| --- | --- |
| `all` | `true` closes all popups, otherwise only the top one. |
| `users` | Only for these users. |
| `browser_id` | Only in this browser. |

```yaml
action: magic_cards_popup.close
data:
  all: true
```

## Device registry

Every browser that loads the card registers itself (browser ID, a name, user agent, the last user and the last-seen time). The list is stored in Home Assistant storage (`magic_cards_popup.devices`) and is shown in the card editor, where an administrator can rename or remove devices. Nothing leaves your Home Assistant.

## Support the project

Magic Cards Popup is free and developed in my spare time. If it saves you time and you would like to support further development, you can buy me a coffee via [PayPal](https://paypal.me/filipjurik). Thank you!

[![Support via PayPal](https://img.shields.io/badge/Support-PayPal-0070ba?logo=paypal&logoColor=white)](https://paypal.me/filipjurik)

## License

[MIT](LICENSE)
