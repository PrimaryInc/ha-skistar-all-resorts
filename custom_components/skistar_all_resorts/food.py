"""Placing restaurants on a resort's piste map (pure Python, no Home Assistant imports)."""

from __future__ import annotations

import math
from typing import Any

from .const import FOOD_MAP_WIDTH, FOOD_MAX_KM, FOOD_PINS


def _km(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Approximate distance in km between two (lat, lon) points; fine for a few km."""
    mid = math.radians((a[0] + b[0]) / 2)
    return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(mid))


def place_food(resort: str, food: list[dict[str, Any]] | None, areas: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Return map pins: [{name, point, map, places}] for the resort's restaurants.

    `map` is the map image URL the pin belongs to, so a card showing another map ignores it.
    Restaurants without coordinates, or too far from every pin, are not shown.
    """
    pins = FOOD_PINS.get(resort)
    shown = next((a["map"] for a in areas.values() if a.get("map")), None)
    if not pins or not food or not shown:
        return []
    scale = shown["width"] / FOOD_MAP_WIDTH
    groups: dict[str, list[dict[str, Any]]] = {name: [] for name, _, _ in pins}
    for place in food:
        if place.get("lat") is None or place.get("lon") is None:
            continue
        spot = (place["lat"], place["lon"])
        name, _, ref = min(pins, key=lambda p: _km(spot, p[2]))
        if _km(spot, ref) <= FOOD_MAX_KM:
            groups[name].append(place)
    return [
        {"name": name, "point": [round(x * scale), round(y * scale)], "map": shown["url"], "places": groups[name]}
        for name, (x, y), _ in pins
        if groups[name]
    ]
