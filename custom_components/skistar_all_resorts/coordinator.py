"""Data update coordinator."""

from __future__ import annotations

from datetime import datetime, timezone, tzinfo
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from . import hours
from .client import SkiStarClient, SkiStarError
from .const import CONF_AREAS, CONF_RESORT, DEFAULT_SCAN_INTERVAL, DOMAIN, RESORTS

_LOGGER = logging.getLogger(__name__)

type SkiStarConfigEntry = ConfigEntry["SkiStarCoordinator"]


class SkiStarCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetches all selected areas of a resort."""

    config_entry: SkiStarConfigEntry

    def __init__(self, hass: HomeAssistant, entry: SkiStarConfigEntry, tz: tzinfo) -> None:
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=DEFAULT_SCAN_INTERVAL
        )
        self.tz = tz
        self.resort = entry.data[CONF_RESORT]
        self.area_slugs: list[str] = entry.options.get(CONF_AREAS) or entry.data[CONF_AREAS]
        self.client = SkiStarClient(async_get_clientsession(hass), self.resort)
        self._food: list[dict[str, Any]] | None = None  # fetched once; rarely changes

    def now(self) -> datetime:
        """Current time at the resort."""
        return datetime.now(self.tz)

    def area_hours(self, slug: str) -> list[str] | None:
        area = (self.data or {}).get("areas", {}).get(slug)
        return hours.hours_for_day(area.get("hours_table", []), self.now().date()) if area else None

    def phase(self, slug: str, item: dict) -> str:
        return hours.item_phase(item, self.area_hours(slug), self.now())

    def area_name(self, slug: str) -> str:
        return RESORTS[self.resort]["areas"].get(slug, slug)

    async def _async_update_data(self) -> dict[str, Any]:
        previous = (self.data or {}).get("areas", {})
        areas: dict[str, Any] = {}
        failures = 0
        for slug in self.area_slugs:
            try:
                areas[slug] = await self.client.async_get_area(slug)
            except SkiStarError as err:
                failures += 1
                _LOGGER.warning("Could not update %s: %s", slug, err)
                if slug in previous:
                    areas[slug] = previous[slug]  # keep last good data
        if failures == len(self.area_slugs):
            raise UpdateFailed("SkiStar pages unavailable")
        # An item can be listed under several areas; keep it in the first one only.
        seen: set[str] = set()
        for area in areas.values():
            unique = []
            for item in area["items"]:
                if item["id"] not in seen:
                    seen.add(item["id"])
                    unique.append(item)
            area["items"] = unique
        try:
            webcams = await self.client.async_get_webcams()
        except SkiStarError as err:
            _LOGGER.debug("Could not update webcams: %s", err)
            webcams = (self.data or {}).get("webcams", [])
        try:
            notice = await self.client.async_get_notice()
        except SkiStarError as err:
            _LOGGER.debug("Could not update notice: %s", err)
            notice = (self.data or {}).get("notice")
        if self._food is None:
            try:
                self._food = await self.client.async_get_food()
            except SkiStarError as err:
                _LOGGER.debug("Could not fetch food and entertainment listing: %s", err)
        return {
            "areas": areas, "webcams": webcams, "notice": notice, "food": self._food,
            "updated": datetime.now(timezone.utc).isoformat(),
        }
