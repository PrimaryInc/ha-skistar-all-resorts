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


def annotate(area: dict[str, Any], now: datetime) -> tuple[list[str] | None, dict[str, dict[str, Any]]]:
    """Return (area hours today, {item id: {phase, hours}})."""
    area_hours = hours_for_day(area.get("hours_table", []), now.date())
    result = {}
    for item in area.get("items", []):
        result[item["id"]] = {
            "phase": item_phase(item, area_hours, now),
            "hours": item.get("hours") or area_hours,
        }
    return area_hours, result
