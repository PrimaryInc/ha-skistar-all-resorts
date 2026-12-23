"""Parser for SkiStar's season opening-hours page (pure Python + BeautifulSoup, no Home Assistant imports).

The page ("Lift opening times", loaded by SkiStar's "All season opening hours" button) lists,
per period, the regular hours plus extra windows: corduroy morning, evening skiing and
"non-stop" days. Each window becomes one dict:

    {"kind": "regular" | "morning" | "evening" | "nonstop" | "late",   # late = some lifts open late
     "from": [month, day], "to": [month, day],      # inclusive, may wrap the year
     "days": [0..6] or None,                        # Monday = 0; None = every day
     "start": "09:00", "end": "19:00",
     "except": [[m1, d1, m2, d2], ...],             # dates the window does not apply
     "area": "<slug>"}                              # only when it belongs to one area

Understood so far: Trysil, Hemsedal, Vemdalen, Sälen and Åre. For a page it can't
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
    (re.compile(r"^corduroy morning\b(?:\s*[-–]\s*exclusive.*|\s*:\s*(.*))?$", re.I), "morning"),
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
    open_end = re.fullmatch(r"(\d{1,2})\.?\s+([A-Za-z]{3,})\s*[–-]\s*end of (?:the )?season", text, re.I)
    if open_end and _month(open_end[2]):
        return [_month(open_end[2]), int(open_end[1])], [6, 30]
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


DUAL = re.compile(
    r"(\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2})\*?\s+in selected lifts\s*\|\s*(\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2})\*?\s+in other lifts", re.I)


def _window(kind: str, span, days, times, area: str | None = None) -> dict[str, Any]:
    window = {
        "kind": kind, "from": span[0], "to": span[1], "days": days,
        "start": times[0], "end": times[1], "except": [],
    }
    if area:
        window["area"] = area
    return window


def _area_of(text: str, areas: dict[str, str]) -> str | None | bool:
    """Area slug named by a line ('Björnrike'), None when it names several areas, False when none."""
    lowered = _clean(text).rstrip("*").lower()
    if lowered in areas:
        return areas[lowered]
    found = {slug for name, slug in areas.items() if re.search(rf"(?<![\w/]){re.escape(name)}(?![\w/])", lowered)}
    return None if len(found) > 1 else False


def parse_schedule(html: str, areas: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """Read the season opening-hours page into windows (see module doc). [] if not understood.

    `areas` maps lower-case area names on the page to the integration's area slugs; with it,
    windows that belong to one area carry `"area": slug` (windows for all areas have none).
    """
    areas = areas or {}
    if "Other open lifts" in html and "Extra opening hours" in html:
        return _parse_per_lift(html, areas)
    soup = BeautifulSoup(html, "html.parser")
    windows: list[dict[str, Any]] = []
    kind = "regular"
    span: tuple[list[int], list[int]] | None = None
    area: str | None = None  # area the next rows belong to (None = all)
    default_times: tuple[str, str] | None = None  # "Open 09:00-19:00 in selected lifts": rows carry days only
    seen_hours = False  # the first table lists the ski areas' open/close dates, not hours
    skipped: dict[str, list[list[int]]] = {}  # kind -> dates that kind does not run on

    for node in soup.descendants:
        if isinstance(node, Tag) and node.name == "tr":
            cells = [_clean(c.get_text(" ")) for c in node.find_all(["td", "th"])]
            times = next((_time_parts(c) for c in reversed(cells) if c and _time_parts(c)), None)
            dual = next((DUAL.search(c) for c in cells if DUAL.search(c)), None)
            if dual:  # "09:00-18:00 in selected lifts | 09:00-15:30 in other lifts": slopes follow the other lifts
                times = _time_parts(dual[2])
            labels = [c for c in cells if c and not _time_parts(c) and not DUAL.search(c)]
            if times is None and default_times and len(labels) >= 2:
                times = default_times  # rows of period + days only
            if times is None:
                # "25-26 March" with no time: that stretch is excluded for the section's earlier windows.
                row_span = parse_span(labels[0]) if len(labels) == 1 else None
                if row_span and seen_hours:
                    skipped.setdefault(kind, []).append([*row_span[0], *row_span[1]])
                continue
            seen_hours = True
            days: list[int] | None = None
            row_span, row_area, skip = span, area, False
            for label in labels:
                named = _area_of(label, areas) if areas else False
                if named is not False:
                    row_area = named
                    continue
                if label.lower().startswith("selected lift"):
                    skip = True  # the regular hours of the slopes follow "other lifts"
                    continue
                parsed = parse_days(label)
                if parsed is not False:
                    days = parsed
                elif parse_span(label):
                    row_span = parse_span(label)
                elif "christmas eve" in label.lower():
                    row_span = ([12, 24], [12, 24])
            if row_span is None or skip:
                continue
            windows.append(_window(kind, row_span, days, times, row_area))
            if dual and kind == "regular":
                windows.append(_window("late", row_span, days, _time_parts(dual[1]), row_area))
            continue
        if not isinstance(node, NavigableString) or node.find_parent("tr") is not None:
            continue
        text = _clean(str(node))
        if not text:
            continue
        if text.lower() == "opening hours":
            kind, span, seen_hours, area, default_times = "regular", None, False, None, None
            continue
        late = re.match(r"^open (\d{1,2}:\d{2})\s*[–-]\s*(\d{1,2}:\d{2}) in selected lifts", text, re.I)
        if late:
            kind, span, area = "late", None, None
            default_times = _time_parts(f"{late[1]}-{late[2]}")
            continue
        for pattern, name in HEADINGS:
            match = pattern.match(text)
            if match:
                kind, span = name, (parse_span(match[1]) if pattern.groups and match[1] else None)
                default_times = None
                break
        else:
            named = _area_of(text, areas) if areas else False
            if named is not False:
                area = named
                continue
            if parse_span(text) and not TIME.match(text):
                span = parse_span(text)
                continue
            special = SPECIAL_TIME.match(text)
            if special and _month(special[2]) and _time_parts(special[3]):
                day = [_month(special[2]), int(special[1])]
                windows.append(_window(kind, (day, list(day)), None, _time_parts(special[3]), area))
                if kind == "regular":  # a short day (24 December) cuts the late lifts as well
                    skipped.setdefault("late", []).append([*day, *day])
                continue
            exception = EXCEPTION.match(text)
            if exception:
                for day, month in SINGLE.findall(exception[1]):
                    if _month(month):
                        skipped.setdefault(kind, []).append([_month(month), int(day), _month(month), int(day)])
    for window in windows:
        window["except"].extend(x for x in skipped.get(window["kind"], []) if x not in window["except"])
    return windows


ANY_TIMES = re.compile(r"(\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2})")


def _lines(html: str) -> list[str]:
    """The page as one text line per table cell / paragraph (Åre lists hours lift by lift)."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    out: list[str] = []
    for node in soup.find_all(["td", "th", "p", "h1", "h2", "h3", "h4", "h5", "li", "div", "span"]):
        if node.find(["td", "th", "p", "h1", "h2", "h3", "h4", "h5", "li", "div", "tr"]):
            continue
        text = _clean(node.get_text(" "))
        if text and (not out or out[-1] != text):
            out.append(text)
    return out


def _parse_per_lift(html: str, areas: dict[str, str]) -> list[dict[str, Any]]:
    """Åre: per area and period, 'Other open lifts' hours are the regular hours; Bergbanan and
    Björnen's lit slopes run later ("late"); an extra row adds evening skiing. Single lifts
    that open early are not modelled."""
    lines = _lines(html)
    windows: list[dict[str, Any]] = []
    span: tuple[list[int], list[int]] | None = None
    area: str | None = None
    extra = False
    pending: tuple[list[int], list[int]] | None = None  # span line in the "Extra opening hours" blocks
    label = ""
    names = sorted(areas, key=len, reverse=True)
    for line in lines:
        low = line.lower().rstrip("*")
        if low == "opening hours":
            extra = False
            continue
        if low == "extra opening hours":
            extra = True
            continue
        found = parse_span(line)
        if found and not line.lower().startswith("closes"):
            if extra and "end of season" in low:
                extra = False  # the next period's own table starts here
            if extra:
                pending = found
            else:
                span, area = found, None
            continue
        if extra:
            match = re.search(r"evening skiing daily\s+(\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2})", line, re.I)
            if match and pending:
                window = _window("evening", pending, [0, 1, 3, 4, 5, 6], _time_parts(match[1]), areas.get("åre by"))
                window["except"].append([12, 31, 12, 31])
                windows.append(window)
            continue
        name = next((n for n in names if low.startswith(n)), None)
        if name and len(line) < 60 and span:
            area, label = areas[name], ""
            continue
        if span is None or area is None:
            continue
        times = _time_parts(line)
        if times:
            lowered = label.lower()
            if "other open lifts" in lowered or lowered.startswith("open lifts") or "depends on snow" in lowered:
                windows.append(_window("regular", span, None, times, area))
            elif "lit slopes" in lowered or lowered.startswith("bergbanan"):
                windows.append(_window("late", span, None, times, area))
            continue
        if low.startswith("bergbanan"):
            label = line
            continue
        if label.lower().startswith("bergbanan") and ANY_TIMES.search(line):
            late = _time_parts(ANY_TIMES.findall(line)[-1])
            windows.append(_window("late", span, None, late, area))
            label = ""
            continue
        close = re.search(r"24 december.*?close at (\d{1,2}):(\d{2})", line, re.I) or re.search(
            r"december 24: all lifts close at (\d{1,2}):(\d{2})", line, re.I)
        if close:
            regular = [w for w in windows if w["kind"] == "regular" and w.get("area") == area]
            start = regular[-1]["start"] if regular else "09:00"
            windows.append(_window("regular", ([12, 24], [12, 24]), None, (start, f"{int(close[1]):02d}:{close[2]}"), area))
            for w in windows:
                if w["kind"] == "late" and w.get("area") == area and area != areas.get("åre by") and w["from"][0] == span[0][0]:
                    w["except"].append([12, 24, 12, 24])
            continue
        label = line
    return windows
