"""Parser for SkiStar's season opening-hours page (pure Python + BeautifulSoup, no Home Assistant imports).

The page ("Lift opening times", loaded by SkiStar's "All season opening hours" button) lists,
per period, the regular hours plus extra windows: corduroy morning, evening skiing and
"non-stop" days. Each window becomes one dict:

    {"kind": "regular" | "morning" | "evening" | "nonstop",
     "from": [month, day], "to": [month, day],      # inclusive, may wrap the year
     "days": [0..6] or None,                        # Monday = 0; None = every day
     "start": "09:00", "end": "19:00",
     "except": [[m1, d1, m2, d2], ...]}             # dates the window does not apply

Only the layouts of Trysil and Hemsedal are understood (clean tables). For a page it can't
read this returns an empty list, so the caller falls back to the old behaviour.
"""

from __future__ import annotations

import re
from typing import Any

from bs4 import BeautifulSoup, NavigableString, Tag

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
TIME = re.compile(r"^\*?(\d{1,2}):(\d{2})\s*[–-]\s*(\d{1,2}):(\d{2})\*?$")
RANGE = re.compile(r"(\d{1,2})\.?\s*([A-Za-z]{3,})?\s*[–-]\s*(\d{1,2})\.?\s+([A-Za-z]{3,})")
SINGLE = re.compile(r"(\d{1,2})\.?\s+([A-Za-z]{3,})")
WEEKDAY = re.compile(r"\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*\b", re.I)
SPECIAL_TIME = re.compile(r"^\*?(\d{1,2})\s+([A-Za-z]{3,}):\s*(\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2})")
EXCEPTION = re.compile(r"^\*?No\b.*?\bon\s+(.+)$", re.I)
HEADINGS = (
    (re.compile(r"^corduroy morning\b\s*(?::\s*(.*))?$", re.I), "morning"),
    (re.compile(r"^evening skiing\b\s*(?::\s*(.*))?$", re.I), "evening"),
    (re.compile(r"^non-?stop\s*$", re.I), "nonstop"),
)


def _month(name: str | None) -> int | None:
    return MONTHS.get((name or "")[:3].lower())


def _clean(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split()).strip()


def _time_parts(text: str) -> tuple[str, str] | None:
    match = TIME.match(_clean(text))
    if not match:
        return None
    return f"{int(match[1]):02d}:{match[2]}", f"{int(match[3]):02d}:{match[4]}"


def parse_span(text: str) -> tuple[list[int], list[int]] | None:
    """'13 February-3 April', '21-28 December', '11 December', 'Start of the season-12 February'."""
    text = _clean(text).rstrip("*")
    if text.lower().startswith("start of the season"):
        end = SINGLE.search(text.split("-", 1)[-1] if "-" in text else text[19:])
        month = _month(end[2]) if end else None
        return ([8, 1], [month, int(end[1])]) if month else None
    match = RANGE.fullmatch(text)
    if match:
        m2 = _month(match[4])
        m1 = _month(match[2]) if match[2] else m2
        if m1 and m2:
            return [m1, int(match[1])], [m2, int(match[3])]
        return None
    match = SINGLE.fullmatch(text)
    if match and _month(match[2]):
        day = [_month(match[2]), int(match[1])]
        return day, list(day)
    return None


def parse_days(label: str) -> list[int] | None | bool:
    """'Monday, Wednesday and Friday' -> [0, 2, 4]; 'Thursday-Friday' -> [3, 4]; 'Daily' -> None.

    Returns False when the label names no weekday and is not 'daily' (so it is not a day label).
    """
    text = label.lower()
    tokens = [m[1].lower() for m in WEEKDAY.finditer(label)]
    if not tokens:
        return None if re.search(r"\b(daily|every day)\b", text) else False
    if len(tokens) == 2 and re.search(r"[a-z]\s*[–-]\s*[a-z]", text):
        first, last = DAYS.index(tokens[0]), DAYS.index(tokens[1])
        return list(range(first, last + 1)) if first <= last else [*range(first, 7), *range(0, last + 1)]
    return sorted({DAYS.index(t) for t in tokens})


def _window(kind: str, span, days, times) -> dict[str, Any]:
    return {
        "kind": kind, "from": span[0], "to": span[1], "days": days,
        "start": times[0], "end": times[1], "except": [],
    }


def parse_schedule(html: str) -> list[dict[str, Any]]:
    """Read the season opening-hours page into windows (see module doc). [] if not understood."""
    soup = BeautifulSoup(html, "html.parser")
    windows: list[dict[str, Any]] = []
    kind = "regular"
    span: tuple[list[int], list[int]] | None = None
    seen_hours = False  # the first table lists the ski areas' open/close dates, not hours
    skipped: dict[str, list[list[int]]] = {}  # kind -> dates that kind does not run on

    for node in soup.descendants:
        if isinstance(node, Tag) and node.name == "tr":
            cells = [_clean(c.get_text(" ")) for c in node.find_all(["td", "th"])]
            times = next((_time_parts(c) for c in reversed(cells) if c and _time_parts(c)), None)
            labels = [c for c in cells if c and not _time_parts(c)]
            if times is None:
                # "25-26 March" with no time: that stretch is excluded for the section's earlier windows.
                row_span = parse_span(labels[0]) if len(labels) == 1 else None
                if row_span and seen_hours:
                    skipped.setdefault(kind, []).append([*row_span[0], *row_span[1]])
                continue
            seen_hours = True
            days: list[int] | None = None
            row_span = span
            for label in labels:
                parsed = parse_days(label)
                if parsed is not False:
                    days = parsed
                elif parse_span(label):
                    row_span = parse_span(label)
                elif "christmas eve" in label.lower():
                    row_span = ([12, 24], [12, 24])
            if row_span is None:
                continue
            windows.append(_window(kind, row_span, days, times))
            continue
        if not isinstance(node, NavigableString) or node.find_parent("tr") is not None:
            continue
        text = _clean(str(node))
        if not text:
            continue
        if text.lower() == "opening hours":
            kind, span, seen_hours = "regular", None, False
            continue
        for pattern, name in HEADINGS:
            match = pattern.match(text)
            if match:
                kind, span = name, (parse_span(match[1]) if pattern.groups and match[1] else None)
                break
        else:
            if parse_span(text) and not TIME.match(text):
                span = parse_span(text)
                continue
            special = SPECIAL_TIME.match(text)
            if special and _month(special[2]) and _time_parts(special[3]):
                day = [_month(special[2]), int(special[1])]
                windows.append(_window(kind, (day, list(day)), None, _time_parts(special[3])))
                continue
            exception = EXCEPTION.match(text)
            if exception:
                for day, month in SINGLE.findall(exception[1]):
                    if _month(month):
                        skipped.setdefault(kind, []).append([_month(month), int(day), _month(month), int(day)])
    for window in windows:
        window["except"].extend(skipped.get(window["kind"], []))
    return windows
