"""Pure HTML parsing for SkiStar's public lift/slope pages (no Home Assistant imports)."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

ITEM_ID = re.compile(r"[?&]item=([ls]-\d+)\b")
GRADE = re.compile(r"\bc-lpv__slope-icon--([\w-]+)")
MAP_DIMENSIONS = re.compile(r"(\d{3,5})x(\d{3,5})\.")
NUMBER = re.compile(r"-?\d+(?:[.,]\d+)?")
TIMES = re.compile(r"(\d{1,2}):(\d{2})\s*[–-]\s*(\d{1,2}):(\d{2})")


def _text(node) -> str:
    return " ".join(node.get_text(" ").split()) if node else ""


def _classes(node) -> str:
    return " ".join(node.get("class", [])) if node else ""


def _number(value: str) -> float | None:
    match = NUMBER.search(value or "")
    return float(match[0].replace(",", ".")) if match else None


def safe_path(path: str | None) -> str:
    """Only accept site-relative paths, never another host."""
    if path and path.startswith("/") and not path.startswith("//"):
        return path
    return ""


def parse_items(html: str) -> tuple[list[dict[str, Any]], str]:
    """Return (items, path_of_map_page) from an area's SimpleView page."""
    soup = BeautifulSoup(html, "html.parser")
    items: dict[str, dict[str, Any]] = {}
    map_path = ""
    for index, row in enumerate(soup.select("li.c-lpv-list__item")):
        icon_classes = " ".join(_classes(n) for n in row.select("[class*=c-lpv-list__]"))
        if "c-lpv-list__lift-icon" in icon_classes:
            kind = "lift"
        elif "c-lpv-list__slope-icon" in icon_classes:
            kind = "slope"
        else:
            continue
        name = _text(row.select_one(".c-lpv-list__item-name"))
        status_node = row.select_one(".c-lpv-list__item-status")
        if not name or status_node is None:
            continue
        trigger = row.select_one("[data-fn-modal-template-data]")
        link = ""
        if trigger:
            match = re.search(r'"url"\s*:\s*"([^"]+)"', trigger["data-fn-modal-template-data"])
            link = safe_path(match[1].replace("&amp;", "&")) if match else ""
        id_match = ITEM_ID.search(link)
        item_id = id_match[1] if id_match else f"unmapped-{index}"
        map_path = map_path or link
        grade = GRADE.search(str(row))
        status = _text(status_node)
        is_open = "c-lpv-list__item-status--is-open" in _classes(status_node)
        item = {
            "id": item_id,
            "kind": kind,
            "name": name,
            "number": _text(row.select_one(".c-lpv-list__item-icon-text")),
            "grade": grade[1] if grade else "",
            "open": is_open,
            "status": status,
            "queue": _text(row.select_one(".c-lpv-list__item-queue-status")),
        }
        times = TIMES.search(status)
        if times:
            item["hours"] = [f"{int(times[1]):02d}:{times[2]}", f"{int(times[3]):02d}:{times[4]}"]
        previous = items.get(item_id)
        # SkiStar lists some items twice; keep the more informative/open one.
        if previous is None or (item["open"] and not previous["open"]):
            items[item_id] = item
    return list(items.values()), map_path


def parse_hours_table(html: str) -> list[dict[str, str]]:
    """Read the "Opening hours <area>" table on an area page: [{label, start, end}]."""
    soup = BeautifulSoup(html, "html.parser")
    for heading in soup.find_all(["h2", "h3"]):
        if "opening hours" not in heading.get_text(" ").lower():
            continue
        table = heading.find_next("table")
        if table is None:
            continue
        rows = []
        for tr in table.find_all("tr"):
            cells = [_text(c) for c in tr.find_all(["td", "th"])]
            if len(cells) < 2:
                continue
            times = TIMES.search(cells[-1])
            if times:
                rows.append({
                    "label": cells[0],
                    "start": f"{int(times[1]):02d}:{times[2]}",
                    "end": f"{int(times[3]):02d}:{times[4]}",
                })
        if rows:
            return rows
    return []


def parse_map(html: str) -> dict[str, Any] | None:
    """Parse the map page: image url, size and marker coordinates per item id."""
    soup = BeautifulSoup(html, "html.parser")
    image = soup.select_one("img.c-lpv-interactive-map__image")
    src = safe_path(image.get("data-src")) if image else ""
    size = MAP_DIMENSIONS.search(urlsplit(src).path) if src else None
    if not size:
        return None
    width, height = int(size[1]), int(size[2])
    points: dict[str, list[int]] = {}
    for holder in soup.select("[data-item-id][data-coords-x][data-coords-y]"):
        try:
            x, y = int(holder["data-coords-x"]), int(holder["data-coords-y"])
        except ValueError:
            continue
        if 0 <= x <= width and 0 <= y <= height:
            points[holder["data-item-id"]] = [x, y]
    return {"url": "https://www.skistar.com" + src, "width": width, "height": height, "points": points}


def parse_weather(html: str) -> dict[str, Any]:
    """Parse conditions, temperature, wind and snow depth from an area page."""
    soup = BeautifulSoup(html, "html.parser")
    result: dict[str, Any] = {}
    condition = soup.select_one(".c-lpv-info-weather__text")
    if condition:
        result["condition"] = _text(condition)
    for box in soup.select(".c-lpv-currentweather__info-box"):
        heading = _text(box.select_one(".c-lpv-currentweather__info-box-heading")).lower()
        values = [_text(v) for v in box.select(".c-lpv-currentweather__info-list-value")]
        if not heading or not values:
            continue
        station: dict[str, Any] = {"temperature": _number(values[0])}
        if len(values) > 1:
            numbers = NUMBER.findall(values[1])
            station["wind"] = float(numbers[0].replace(",", ".")) if numbers else None
            station["gust"] = float(numbers[1].replace(",", ".")) if len(numbers) > 1 else None
        result[heading] = station
    snow: dict[str, float | None] = {}
    for box in soup.select(".c-lpv-info-box"):
        heading = box.select_one(".c-lpv-snow__info-box-heading")
        value = box.select_one(".c-lpv-info-snow__value-number")
        if heading and value:
            snow[_text(heading).lower()] = _number(_text(value))
    if snow:
        result["snow"] = snow
    return result


PROBLEM = re.compile(r"\b(not|delay\w*|clos\w*|stopp\w*|out of|technical|issue\w*|disrupt\w*|suspend\w*|cancel\w*|wind|fault\w*|problem\w*|unavailable|limited)\b|n't", re.I)
ALL_CLEAR = re.compile(r"\b(is|are|has|have|now|again|been)\b[^.]{0,25}\b(open|opened|reopened|running|operating|operational|resumed)\b|\breopen(?:ed|s)\b|\bback in operation\b|\bnormal\b", re.I)


def notice_is_issue(text: str) -> bool:
    """False when the notice only says things are fine again (e.g. "T7 Trysilgondolen is open")."""
    if PROBLEM.search(text):
        return True
    return not ALL_CLEAR.search(text)


def parse_notice(html: str) -> dict[str, str] | None:
    """The resort's "Right now" operations notice (e.g. a lift delayed by a technical issue), if SkiStar shows one."""
    soup = BeautifulSoup(html, "html.parser")
    for box in soup.select(".c-alert--highlight"):
        heading = _text(box.select_one(".c-alert__heading"))
        text = _text(box.select_one(".c-alert__description"))
        if heading and text and "error occured" not in heading.lower() and "could not load" not in text.lower():
            return {"title": heading, "text": text, "published": _text(box.select_one(".c-alert__meta")).removeprefix("Published:").strip(), "issue": notice_is_issue(text)}
    return None


def parse_webcams(html: str) -> list[dict[str, str]]:
    """Parse a resort's WebCamList fragment: [{id, name, image}] (image = current snapshot id)."""
    soup = BeautifulSoup(html, "html.parser")
    cameras = []
    for node in soup.select("[data-webcam-id]"):
        image = node.select_one("img")
        source = (image.get("data-src") or image.get("src") or "") if image else ""
        match = re.search(r"/WebcamImage/(\d+)/", source)
        webcam_id = node.get("data-webcam-id", "")
        if webcam_id.isdigit() and match:
            cameras.append({
                "id": webcam_id,
                "name": node.get("data-webcam-name") or _text(node.select_one(".c-lpv-webcam__list-item-name")),
                "image": match[1],
            })
    return cameras


def build_area(html: str, map_html: str | None) -> dict[str, Any] | None:
    """Combine an area page (+ optional map page) into one structure.

    Returns None when the page does not look like a lift/slope list, so a
    changed layout surfaces as an error instead of silently empty data.
    """
    items, map_path = parse_items(html)
    if not {item["kind"] for item in items} >= {"lift", "slope"}:
        return None
    map_data = parse_map(map_html) if map_html else None
    if map_data:
        for item in items:
            point = map_data["points"].get(item["id"])
            if point:
                item["point"] = point
        map_data = {k: v for k, v in map_data.items() if k != "points"}
    return {
        "items": items,
        "map": map_data,
        "weather": parse_weather(html),
        "hours_table": parse_hours_table(html),
        "map_path": map_path,
    }


GEO = re.compile(r"query=(-?\d+\.\d+),(-?\d+\.\d+)")


def parse_food(html: str) -> list[dict[str, Any]]:
    """Return the restaurants/bars/cafés listed on a resort's public "Food and
    entertainment" page (also called "Dine and nightlife" or "Mat och nöje").

    Each item: name, text (English description), tags (filter chips SkiStar
    shows, e.g. "Lunch", "Child-friendly"), phone, address, lat/lon (from the
    Google Maps link, when present), website, facebook, booking (all URLs or
    None). Nothing here needs a login; this only reads the public page.
    """
    soup = BeautifulSoup(html, "html.parser")
    out: list[dict[str, Any]] = []
    for block in soup.select("div.restaurantblock"):
        card = block.select_one(".c-restaurant")
        if not card:
            continue
        name = _text(card.select_one(".c-restaurant__heading"))
        if not name:
            continue
        text = _text(card.select_one(".c-restaurant__text"))
        tags = [t.strip() for t in (block.get("data-fn-element-filter-element") or "").split(",") if t.strip()]
        entry: dict[str, Any] = {
            "name": name, "text": text, "tags": tags,
            "phone": None, "address": None, "lat": None, "lon": None,
            "website": None, "facebook": None, "booking": None,
        }
        for li in card.select(".c-restaurant__info-list-item"):
            link = li.find("a")
            href = link.get("href") if link else None
            icon = li.select_one("[class*='c-icon--2xs']")
            icon_class = _classes(icon)
            # The visible label is in a ".u-append-inline-icon" span; a hidden ".sds-sr-only"
            # span ("Opens in new window") sits next to it and must not leak into the text.
            label_node = link.select_one(".u-append-inline-icon") if link else None
            label = _text(label_node) if label_node else _text(link)
            if href and href.startswith("tel:"):
                entry["phone"] = href[4:].strip() or None
            elif href and "maps/search" in href:
                entry["address"] = label or None
                geo = GEO.search(href)
                if geo:
                    entry["lat"], entry["lon"] = float(geo[1]), float(geo[2])
            elif "facebook" in icon_class:
                entry["facebook"] = href
            elif "calendar-days" in icon_class:
                entry["booking"] = href
            elif "cabin-solid" in icon_class and href:
                entry["website"] = href
        out.append(entry)
    return out
