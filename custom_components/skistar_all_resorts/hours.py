"""Opening-hours logic (pure Python, no Home Assistant imports).

SkiStar's "Open" means the lift/slope is in operation, not that it is running this
minute; the daily hours decide that. Hours come from the item's own status text
("Open 9:00 – 15:30") or, failing that, from the area's hours table.
"""

from __future__ import annotations

from datetime import date, datetime
import re
from typing import Any

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
RANGE = re.compile(r"(\d{1,2})\.?\s+([A-Za-z]{3,})\.?\s*[–-]\s*(\d{1,2})\.?\s+([A-Za-z]{3,})")
WEEKDAY = re.compile(r"\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*\b", re.I)
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
TIMES = re.compile(r"(\d{1,2}):(\d{2})\s*[–-]\s*(\d{1,2}):(\d{2})")

PHASES_RUNNING = ("running", "open")
EXTRA_KINDS = ("morning", "evening", "nonstop", "late")  # late = some lifts open late (Vemdalen)


def parse_times(text: str | None) -> list[str] | None:
    """'Open 9:00 – 15:30' -> ['09:00', '15:30'] (zero padded so strings compare)."""
    match = TIMES.search(text or "")
    if not match:
        return None
    start = f"{int(match[1]):02d}:{match[2]}"
    end = f"{int(match[3]):02d}:{match[4]}"
    return [start, end]


def _month(name: str) -> int | None:
    return MONTHS.get(name[:3].lower())


def _weekday_match(label: str, today: date) -> bool | None:
    """'Fri-Sat', 'Sun-Thu', 'Saturday', 'Mon, Wed' -> does today match? None if no weekday named."""
    tokens = [m[1].lower() for m in WEEKDAY.finditer(label)]
    if not tokens:
        return None
    index = today.weekday()
    if len(tokens) == 2 and re.search(r"[–-]\s*\w", label):  # a range, possibly wrapping the week
        first, last = DAYS.index(tokens[0]), DAYS.index(tokens[1])
        return first <= index <= last if first <= last else (index >= first or index <= last)
    return DAYS[index] in tokens


def _row_priority(label: str, today: date) -> int:
    """How specifically a hours row applies to `today` (0 = not at all)."""
    text = label.lower()
    if "christmas eve" in text or "julaften" in text or re.search(r"\b24\.?\s*dec", text):
        return 3 if (today.month, today.day) == (12, 24) else 0
    match = RANGE.search(label)
    if match:
        m1, m2 = _month(match[2]), _month(match[4])
        if not m1 or not m2:
            return 0
        start, end, now = (m1, int(match[1])), (m2, int(match[3])), (today.month, today.day)
        inside = start <= now <= end if start <= end else (now >= start or now <= end)
        return 2 if inside else 0
    weekday = _weekday_match(label, today)
    if weekday is not None:
        return 2 if weekday else 0
    # "Daily", or a general fallback row such as Åre's "Other/All open lifts" (other rows name single lifts).
    if "daily" in text or "every day" in text or "other open" in text or "all open" in text:
        return 1
    return 0


def hours_for_day(table: list[dict[str, Any]], today: date) -> list[str] | None:
    """Pick the most specific row of an area's hours table that applies today."""
    best, best_priority = None, 0
    for row in table or []:
        priority = _row_priority(row.get("label", ""), today)
        if priority > best_priority:
            best, best_priority = row, priority
    return [best["start"], best["end"]] if best else None


def item_phase(item: dict[str, Any], area_hours: list[str] | None, now: datetime) -> str:
    """closed | opens_later | running | closed_for_day | open (open, hours unknown)."""
    if not item.get("open"):
        return "closed"
    hours = item.get("hours") or area_hours
    if not hours:
        return "open"
    current = now.strftime("%H:%M")
    if current < hours[0]:
        return "opens_later"
    if current >= hours[1]:
        return "closed_for_day"
    return "running"


def _in_span(start: list[int], end: list[int], today: date) -> bool:
    first, last, now = tuple(start), tuple(end), (today.month, today.day)
    return first <= now <= last if first <= last else (now >= first or now <= last)


def window_applies(window: dict[str, Any], today: date) -> bool:
    """Does a schedule window (see schedule.py) apply on `today`?"""
    if not _in_span(window["from"], window["to"], today):
        return False
    if window.get("days") is not None and today.weekday() not in window["days"]:
        return False
    return not any(_in_span(x[:2], x[2:], today) for x in window.get("except", []))


def for_area(schedule: list[dict[str, Any]] | None, slug: str | None) -> list[dict[str, Any]]:
    """The schedule windows that apply to one area: those for all areas plus that area's own."""
    return [w for w in schedule or [] if w.get("area") in (None, slug)]


def regular_hours(schedule: list[dict[str, Any]] | None, today: date) -> list[str] | None:
    """Regular opening hours from the season schedule (a single-date row such as Christmas Eve wins)."""
    best, best_rank = None, 0
    for window in schedule or []:
        if window["kind"] != "regular" or not window_applies(window, today):
            continue
        rank = 2 if window["from"] == window["to"] else 1
        if rank > best_rank:
            best, best_rank = window, rank
    return [best["start"], best["end"]] if best else None


def extra_window(schedule: list[dict[str, Any]] | None, now: datetime) -> dict[str, Any] | None:
    """The morning/evening/non-stop window that covers `now`, if any (non-stop wins)."""
    current, found = now.strftime("%H:%M"), None
    for window in schedule or []:
        if window["kind"] not in EXTRA_KINDS or not window_applies(window, now.date()):
            continue
        if window["start"] <= current < window["end"] and (found is None or window["kind"] == "nonstop"):
            found = window
    return found


def annotate(
    area: dict[str, Any], now: datetime, schedule: list[dict[str, Any]] | None = None, slug: str | None = None
) -> tuple[list[str] | None, dict[str, dict[str, Any]]]:
    """Return (area hours today, {item id: {phase, hours}}).

    Slopes carry no hours of their own, so they are judged from what is known:
    * no hours known for the area (hours_table empty): follow the area's lifts. When every open
      lift is outside its hours the slope is "closed_for_day" (or "opens_later"); with a lift
      running, or no open lift to judge by, it stays "open".
    * with a season `schedule`: a non-stop window covering now makes slopes "running" until it
      ends while a lift with its own hours runs; a morning/evening window only sets `window`
      on them, because SkiStar says which lifts run but not which slopes are groomed or lit.
    * otherwise, when a lift with its own hours runs after the slopes' regular hours, the closed
      slopes get `window` = "later" (the card then shows a note instead of claiming they're open).
    """
    schedule = for_area(schedule, slug)
    area_hours = hours_for_day(area.get("hours_table", []), now.date()) or regular_hours(schedule, now.date())
    items = area.get("items", [])
    result = {
        item["id"]: {"phase": item_phase(item, area_hours, now), "hours": item.get("hours") or area_hours}
        for item in items
    }
    lifts = [i for i in items if i.get("kind") == "lift" and i.get("open")]
    running_own = any(i.get("hours") and result[i["id"]]["phase"] == "running" for i in lifts)
    if area_hours is None and lifts:
        phases = {result[i["id"]]["phase"] for i in lifts}
        if not phases & {"running", "open"}:
            waiting = phases == {"opens_later"}
            span = [i["hours"] for i in lifts if i.get("hours")]
            for item in items:
                entry = result[item["id"]]
                if item.get("kind") == "slope" and entry["phase"] == "open":
                    entry["phase"] = "opens_later" if waiting and span else "closed_for_day"
                    entry["hours"] = [min(h[0] for h in span), max(h[1] for h in span)] if span else None
    window = extra_window(schedule, now)
    if running_own:
        for item in items:
            entry = result[item["id"]]
            if item.get("kind") != "slope" or item.get("hours") or entry["phase"] not in ("closed_for_day", "opens_later"):
                continue
            entry["window"] = window["kind"] if window else "later"
            if window and window["kind"] == "nonstop":
                entry["hours"] = [window["start"], window["end"]]
                entry["phase"] = "running"
    return area_hours, result


def active_note(
    phases: list[dict[str, dict[str, Any]]], items: list[dict[str, Any]],
    schedule: list[dict[str, Any]] | None, now: datetime, slugs: list[str] | None = None,
) -> dict[str, str] | None:
    """What to tell the user while lifts run outside the slopes' regular hours.

    A morning/evening/non-stop window that covers now (and has a lift running on its own hours)
    gives that window; otherwise, if slopes were tagged "later", the running lifts' hours.
    `items` are all items of the resort and `phases` the matching annotate() results (one per area).
    """
    merged = {k: v for area in phases for k, v in area.items()}
    running = [
        i for i in items
        if i.get("kind") == "lift" and i.get("hours") and merged.get(i["id"], {}).get("phase") == "running"
    ]
    if not running:
        return None
    windows = [extra_window(for_area(schedule, slug), now) for slug in (slugs or [None])]
    window = next((w for w in windows if w and w["kind"] == "nonstop"), None) or next((w for w in windows if w), None)
    if window:
        return {"kind": window["kind"], "start": window["start"], "end": window["end"]}
    if any(v.get("window") == "later" for v in merged.values()):
        return {"kind": "later", "start": min(i["hours"][0] for i in running), "end": max(i["hours"][1] for i in running)}
    return None
