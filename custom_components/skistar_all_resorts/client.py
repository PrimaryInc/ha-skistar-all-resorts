"""Async fetching of SkiStar pages."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import ORIGIN, REQUEST_TIMEOUT, RESORTS, USER_AGENT
from .schedule import parse_schedule
from .scraper import build_area, parse_food, parse_items, parse_notice, parse_webcams, safe_path


class SkiStarError(Exception):
    """Raised when SkiStar's pages can't be read or understood."""


class SkiStarClient:
    """Reads public SkiStar pages."""

    def __init__(self, session: aiohttp.ClientSession, resort: str) -> None:
        self._session = session
        self._resort = RESORTS[resort]

    async def _get(self, path: str) -> str:
        path = safe_path(path)
        if not path:
            raise SkiStarError("invalid path")
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT):
                response = await self._session.get(
                    ORIGIN + path, headers={"User-Agent": USER_AGENT}
                )
                response.raise_for_status()
                return (await response.read()).decode("utf-8", "replace")
        except (aiohttp.ClientError, TimeoutError) as err:
            raise SkiStarError(str(err)) from err

    async def async_get_area(self, slug: str) -> dict[str, Any]:
        """Fetch one area (lifts, slopes, weather, map)."""
        base = self._resort["base"]
        path = f"{base}/SimpleView/" if slug == self._resort["single"] else f"{base}/{slug}/SimpleView/"
        html = await self._get(path)
        _, map_path = parse_items(html)
        map_html = None
        if map_path:
            try:
                map_html = await self._get(map_path)
            except SkiStarError:
                map_html = None  # still useful without marker positions
        area = build_area(html, map_html)
        if area is None:
            raise SkiStarError(f"unexpected page layout for {slug}")
        area.pop("map_path", None)
        return area

    async def async_get_notice(self) -> dict[str, str] | None:
        """Fetch the resort's current "Right now" notice (shown on the resort's weather-and-slopes page)."""
        return parse_notice(await self._get(self._resort["base"] + "/"))

    async def async_get_webcams(self) -> list[dict[str, str]]:
        """Fetch the resort's webcam list with each camera's current snapshot id."""
        return parse_webcams(await self._get(self._resort["webcams"] + "WebCamList/"))

    async def async_get_food(self) -> list[dict[str, Any]]:
        """Fetch the resort's public "Food and entertainment" listing (restaurants, bars, cafés)."""
        return parse_food(await self._get(self._resort["food"]))

    async def async_get_schedule(self) -> list[dict[str, Any]] | None:
        """Fetch the season opening-hours windows (None when this resort's page isn't supported)."""
        path = self._resort.get("schedule")
        return parse_schedule(await self._get(path), self._resort.get("schedule_areas")) if path else None
