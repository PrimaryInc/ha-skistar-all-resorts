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

    A pin may name the area whose map it sits on (4th item); without one it sits on the first map.
    `map` is the map image URL the pin belongs to, so a card showing another map ignores it.
    Restaurants without coordinates, or too far from every pin, are not shown.
    """
    pins = FOOD_PINS.get(resort)
    first = next((a["map"] for a in areas.values() if a.get("map")), None)
    if not pins or not food or not first:
        return []

    def map_of(pin: tuple) -> dict[str, Any] | None:
        if len(pin) > 3:
            return (areas.get(pin[3]) or {}).get("map")
        return first

    groups: dict[str, list[dict[str, Any]]] = {pin[0]: [] for pin in pins}
    for place in food:
        if place.get("lat") is None or place.get("lon") is None:
            continue
        spot = (place["lat"], place["lon"])
        pin = min(pins, key=lambda p: _km(spot, p[2]))
        if _km(spot, pin[2]) <= FOOD_MAX_KM:
            groups[pin[0]].append(place)
    out = []
    for pin in pins:
        shown = map_of(pin)
        if not shown or not groups[pin[0]]:
            continue
        scale = shown["width"] / FOOD_MAP_WIDTH
        (x, y) = pin[1]
        out.append({"name": pin[0], "point": [round(x * scale), round(y * scale)], "map": shown["url"], "places": groups[pin[0]]})
    return out
