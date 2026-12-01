"""Magic Cards Popup – services + device registry for the custom:magic-cards-popup card.

The services only fire events on the Home Assistant bus. The magic-cards-popup.js
frontend module (loaded by magic-cards.js) listens for them in every open
browser and shows the popup there.

The integration also keeps a small registry of the browsers/devices that loaded the
card, so the card editor can offer them in a "allowed devices" list.

configuration.yaml:
    magic_cards_popup:
"""

from __future__ import annotations

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, ServiceCall
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util

DOMAIN = "magic_cards_popup"
EVENT_OPEN = f"{DOMAIN}_open"
EVENT_CLOSE = f"{DOMAIN}_close"

STORAGE_VERSION = 1
STORAGE_KEY = f"{DOMAIN}.devices"
SAVE_DELAY = 5

CONFIG_SCHEMA = cv.empty_config_schema(DOMAIN)

_TARGET = {
    vol.Optional("users"): vol.All(cv.ensure_list, [cv.string]),
    vol.Optional("browser_id"): cv.string,
}

# Any other key (card, width, position, animation, ...) is passed to the popup as-is.
OPEN_SCHEMA = vol.Schema({vol.Optional("id"): cv.string, **_TARGET}, extra=vol.ALLOW_EXTRA)
CLOSE_SCHEMA = vol.Schema({vol.Optional("all", default=False): cv.boolean, **_TARGET})


def _save(hass: HomeAssistant) -> None:
    data = hass.data[DOMAIN]
    data["store"].async_delay_save(lambda: {"devices": data["devices"]}, SAVE_DELAY)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the services and the device registry."""
    store: Store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
    stored = await store.async_load() or {}
    hass.data[DOMAIN] = {"store": store, "devices": stored.get("devices", {})}

    async def _open(call: ServiceCall) -> None:
        hass.bus.async_fire(EVENT_OPEN, dict(call.data), context=call.context)

    async def _close(call: ServiceCall) -> None:
        hass.bus.async_fire(EVENT_CLOSE, dict(call.data), context=call.context)

    hass.services.async_register(DOMAIN, "open", _open, schema=OPEN_SCHEMA)
    hass.services.async_register(DOMAIN, "close", _close, schema=CLOSE_SCHEMA)

    websocket_api.async_register_command(hass, ws_register_device)
    websocket_api.async_register_command(hass, ws_list_devices)
    websocket_api.async_register_command(hass, ws_rename_device)
    websocket_api.async_register_command(hass, ws_remove_device)
    return True


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/register_device",
        vol.Required("browser_id"): cv.string,
        vol.Optional("name"): cv.string,
        vol.Optional("user_agent"): cv.string,
    }
)
@websocket_api.async_response
async def ws_register_device(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Called by the card in every browser that loads it."""
    devices = hass.data[DOMAIN]["devices"]
    browser_id = msg["browser_id"]
    dev = devices.get(browser_id, {})
    dev.setdefault("name", msg.get("name") or browser_id)  # a name set by the user is kept
    dev["user_agent"] = (msg.get("user_agent") or "")[:300]
    dev["user_id"] = connection.user.id
    dev["user_name"] = connection.user.name
    dev["last_seen"] = dt_util.utcnow().isoformat()
    devices[browser_id] = dev
    _save(hass)
    connection.send_result(msg["id"], {"name": dev["name"]})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/list_devices"})
@websocket_api.async_response
async def ws_list_devices(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    devices = hass.data[DOMAIN]["devices"]
    connection.send_result(msg["id"], [{"id": key, **value} for key, value in devices.items()])


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/rename_device",
        vol.Required("browser_id"): cv.string,
        vol.Required("name"): cv.string,
    }
)
@websocket_api.async_response
async def ws_rename_device(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    devices = hass.data[DOMAIN]["devices"]
    if msg["browser_id"] not in devices:
        connection.send_error(msg["id"], "not_found", "Unknown device")
        return
    devices[msg["browser_id"]]["name"] = msg["name"].strip() or msg["browser_id"]
    _save(hass)
    connection.send_result(msg["id"], {"name": devices[msg["browser_id"]]["name"]})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/remove_device", vol.Required("browser_id"): cv.string}
)
@websocket_api.async_response
async def ws_remove_device(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    hass.data[DOMAIN]["devices"].pop(msg["browser_id"], None)
    _save(hass)
    connection.send_result(msg["id"], {})
