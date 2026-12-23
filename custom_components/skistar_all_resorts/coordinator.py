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
        self._schedule: list[dict[str, Any]] | None = None
        self._schedule_day = None  # date the season schedule was last fetched
        self._phases: tuple[Any, dict[str, Any]] | None = None  # (cache key, {slug: phases})

    def now(self) -> datetime:
        """Current time at the resort."""
        return datetime.now(self.tz)

    def _annotated(self, slug: str) -> tuple[list[str] | None, dict[str, dict[str, Any]]] | None:
        """(area hours, {item id: phase info}) for one area, cached per minute and data refresh."""
        area = (self.data or {}).get("areas", {}).get(slug)
        if not area:
            return None
        now = self.now()
        key = (now.strftime("%Y-%m-%d %H:%M"), (self.data or {}).get("updated"))
        if self._phases is None or self._phases[0] != key:
            self._phases = (key, {})
        cache = self._phases[1]
        if slug not in cache:
            cache[slug] = hours.annotate(area, now, (self.data or {}).get("schedule"), slug)
        return cache[slug]

    def area_hours(self, slug: str) -> list[str] | None:
        annotated = self._annotated(slug)
        return annotated[0] if annotated else None

    def phase(self, slug: str, item: dict) -> str:
        annotated = self._annotated(slug)
        entry = annotated[1].get(item["id"]) if annotated else None
        return entry["phase"] if entry else hours.item_phase(item, self.area_hours(slug), self.now())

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
        today = self.now().date()
        if self._schedule_day != today:  # the season schedule changes rarely: once a day is enough
            try:
                self._schedule = await self.client.async_get_schedule()
                self._schedule_day = today
                if self._schedule is not None and not self._schedule:
                    _LOGGER.warning("Season opening-hours page for %s could not be read; its layout may have changed", self.resort)
            except SkiStarError as err:
                _LOGGER.debug("Could not fetch the season opening hours: %s", err)
        return {
            "areas": areas, "webcams": webcams, "notice": notice, "food": self._food,
            "schedule": self._schedule,
            "updated": datetime.now(timezone.utc).isoformat(),
        }
