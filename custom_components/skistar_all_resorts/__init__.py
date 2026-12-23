"""SkiStar All Resorts: lift, slope and snow status from SkiStar's public pages."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util
import voluptuous as vol
import homeassistant.helpers.config_validation as cv

from . import hours
from .cameras import place_cameras
from .food import place_food
from .const import DOMAIN, RESORTS
from .coordinator import SkiStarConfigEntry, SkiStarCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]
CARD_URL = f"/{DOMAIN}_static/skistar-resort-card.js"
CARD_VERSION = "0.2.10"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the dashboard card(s) and register the data commands."""
    card = Path(__file__).parent / "frontend" / "skistar-resort-card.js"
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(card), False)])
    add_extra_js_url(hass, f"{CARD_URL}?v={CARD_VERSION}")
    websocket_api.async_register_command(hass, ws_data)
    websocket_api.async_register_command(hass, ws_resorts)
    websocket_api.async_register_command(hass, ws_set_default)
    return True


@websocket_api.websocket_command({vol.Required("type"): "skistar_all_resorts/resorts"})
@callback
def ws_resorts(hass: HomeAssistant, connection, msg: dict) -> None:
    """List the resorts that are set up, for the card's resort picker."""
    found = [
        {"entry_id": e.entry_id, "key": e.data["resort"], "name": RESORTS[e.data["resort"]]["name"], "default": bool(e.options.get("default"))}
        for e in hass.config_entries.async_loaded_entries(DOMAIN)
    ]
    connection.send_result(msg["id"], sorted(found, key=lambda r: r["name"]))


@websocket_api.websocket_command({vol.Required("type"): "skistar_all_resorts/set_default", vol.Required("entry_id"): str})
@websocket_api.require_admin
@callback
def ws_set_default(hass: HomeAssistant, connection, msg: dict) -> None:
    """Mark one resort as the card's default (only one at a time)."""
    entries = hass.config_entries.async_entries(DOMAIN)
    if not any(e.entry_id == msg["entry_id"] for e in entries):
        connection.send_error(msg["id"], "not_found", "Unknown resort")
        return
    for entry in entries:
        wanted = entry.entry_id == msg["entry_id"]
        if bool(entry.options.get("default")) != wanted:
            hass.config_entries.async_update_entry(entry, options={**entry.options, "default": wanted})
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command(
    {vol.Required("type"): "skistar_all_resorts/data", vol.Optional("entry_id"): str}
)
@websocket_api.async_response
async def ws_data(hass: HomeAssistant, connection, msg: dict) -> None:
    """Return the current resort data to the dashboard card."""
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if wanted := msg.get("entry_id"):
        entries = [e for e in entries if e.entry_id == wanted]
    if not entries:
        connection.send_error(msg["id"], "not_found", "No SkiStar entry loaded")
        return
    coordinator: SkiStarCoordinator = entries[0].runtime_data
    now = coordinator.now()
    areas = {}
    schedule = (coordinator.data or {}).get("schedule")
    all_phases, all_items, all_slugs = [], [], []
    for slug, area in (coordinator.data or {}).get("areas", {}).items():
        area_hours, phases = hours.annotate(area, now, schedule, slug)
        all_phases.append(phases)
        all_slugs.append(slug)
        all_items.extend(area["items"])
        items = [{**item, **phases[item["id"]]} for item in area["items"]]
        areas[slug] = {**area, "name": coordinator.area_name(slug), "items": items, "hours_today": area_hours}
    resort = RESORTS[coordinator.resort]
    connection.send_result(
        msg["id"],
        {
            "entry_id": entries[0].entry_id,
            "resort": {"key": coordinator.resort, "name": resort["name"], "webcam_page": resort["webcams"]},
            "areas": areas,
            "extra_hours": hours.active_note(all_phases, all_items, schedule, now, all_slugs),
            "notice": (coordinator.data or {}).get("notice"),
            "food_pins": place_food(coordinator.resort, (coordinator.data or {}).get("food"), areas),
            "cameras": place_cameras(coordinator.resort, (coordinator.data or {}).get("webcams", []), areas),
            "updated": (coordinator.data or {}).get("updated"),
            "now": now.isoformat(),
        },
    )


async def async_setup_entry(hass: HomeAssistant, entry: SkiStarConfigEntry) -> bool:
    tz = await dt_util.async_get_time_zone(RESORTS[entry.data["resort"]]["tz"]) or dt_util.get_default_time_zone()
    coordinator = SkiStarCoordinator(hass, entry, tz)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    # Re-evaluate "running now" every minute without fetching SkiStar again.
    @callback
    def _tick(_now) -> None:
        coordinator.async_update_listeners()

    entry.async_on_unload(async_track_time_interval(hass, _tick, timedelta(minutes=1)))
    return True


async def _reload(hass: HomeAssistant, entry: SkiStarConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: SkiStarConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
