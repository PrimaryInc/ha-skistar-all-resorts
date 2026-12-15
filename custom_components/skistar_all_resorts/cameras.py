"""Placing webcams on a resort's piste map (pure Python, no Home Assistant imports)."""

from __future__ import annotations

import re
from typing import Any

from .const import CAMERA_POINTS

CODE = re.compile(r"\(([^()]{1,6})\)")
LIFT_OFFSET = 45  # draw the camera marker a little above the lift marker it belongs to


def place_cameras(resort: str, webcams: list[dict[str, str]], areas: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Return webcams with an optional map position: {id, name, image, point?, map?}.

    Hand-placed positions (CAMERA_POINTS) win. Otherwise a camera named after a lift code,
    e.g. "Kabinbanan (Å29) Bergstation", is placed beside that lift. `map` is the map image URL the
    position belongs to, so a card showing another area's map ignores it.
    """
    fixed = CAMERA_POINTS.get(resort, {})
    first_map = next((a["map"]["url"] for a in areas.values() if a.get("map")), None)
    lifts: dict[str, tuple[list[int], str]] = {}
    for area in areas.values():
        if not area.get("map"):
            continue
        for item in area["items"]:
            if item["kind"] == "lift" and item.get("point") and item.get("number"):
                lifts.setdefault(item["number"].lower(), (item["point"], area["map"]["url"]))
    result = []
    for cam in webcams:
        entry: dict[str, Any] = {"id": cam["id"], "name": cam["name"], "image": cam["image"]}
        spot = fixed.get(cam["id"])
        if spot:
            slug = spot[2] if len(spot) > 2 else None
            url = areas[slug]["map"]["url"] if slug in areas and areas[slug].get("map") else first_map
            if url:
                entry["point"], entry["map"] = list(spot[:2]), url
        if "point" not in entry:
            code = CODE.search(cam["name"])
            if code and code[1].lower() in lifts:
                (x, y), url = lifts[code[1].lower()]
                entry["point"], entry["map"] = [x, max(y - LIFT_OFFSET, 0)], url
        result.append(entry)
    return result
