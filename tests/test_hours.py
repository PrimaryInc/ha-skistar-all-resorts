"""Opening-hours logic tests."""

import importlib.util
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).parent
spec = importlib.util.spec_from_file_location("skistar_hours", ROOT.parent / "custom_components" / "skistar_all_resorts" / "hours.py")
hours = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hours)

TABLE = [
    {"label": "4 Dec–12 Feb", "start": "09:00", "end": "15:30"},
    {"label": "Christmas Eve", "start": "09:00", "end": "14:00"},
]


def at(h, m=0, month=12, day=15):
    return datetime(2026, month, day, h, m)


def test_parse_times():
    assert hours.parse_times("Open  9:00 – 15:30") == ["09:00", "15:30"]
    assert hours.parse_times("09:00-15:30*") == ["09:00", "15:30"]
    assert hours.parse_times("Closed") is None


def test_range_and_christmas_eve():
    assert hours.hours_for_day(TABLE, date(2026, 12, 15)) == ["09:00", "15:30"]
    assert hours.hours_for_day(TABLE, date(2026, 12, 24)) == ["09:00", "14:00"]
    assert hours.hours_for_day(TABLE, date(2027, 2, 12)) == ["09:00", "15:30"]
    assert hours.hours_for_day(TABLE, date(2027, 2, 13)) is None


def test_daily_and_unknown():
    assert hours.hours_for_day([{"label": "Daily", "start": "09:00", "end": "15:30"}], date(2026, 3, 1)) == ["09:00", "15:30"]
    assert hours.hours_for_day([{"label": "Weird", "start": "09:00", "end": "15:30"}], date(2026, 3, 1)) is None


def test_year_wrap_range():
    table = [{"label": "20 Dec–10 Jan", "start": "08:00", "end": "16:00"}]
    assert hours.hours_for_day(table, date(2027, 1, 5)) == ["08:00", "16:00"]
    assert hours.hours_for_day(table, date(2026, 12, 25)) == ["08:00", "16:00"]
    assert hours.hours_for_day(table, date(2026, 6, 1)) is None


def test_phases():
    item = {"open": True}
    area = ["09:00", "15:30"]
    assert hours.item_phase(item, area, at(8, 59)) == "opens_later"
    assert hours.item_phase(item, area, at(9, 0)) == "running"
    assert hours.item_phase(item, area, at(15, 29)) == "running"
    assert hours.item_phase(item, area, at(15, 30)) == "closed_for_day"
    assert hours.item_phase({"open": False}, area, at(12)) == "closed"
    assert hours.item_phase(item, None, at(12)) == "open"


def test_item_hours_override_area():
    item = {"open": True, "hours": ["10:00", "12:00"]}
    assert hours.item_phase(item, ["09:00", "15:30"], at(13)) == "closed_for_day"


def test_annotate():
    area = {"hours_table": TABLE, "items": [{"id": "l-1", "open": True}, {"id": "l-2", "open": False}]}
    area_hours, phases = hours.annotate(area, at(20))
    assert area_hours == ["09:00", "15:30"]
    assert phases["l-1"]["phase"] == "closed_for_day"
    assert phases["l-2"]["phase"] == "closed"


def test_weekday_ranges_salen():
    table = [
        {"label": "Fri-Sat", "start": "09:00", "end": "18:00"},
        {"label": "Sun-Thu", "start": "09:00", "end": "15:30"},
    ]
    assert hours.hours_for_day(table, date(2026, 12, 18)) == ["09:00", "18:00"]  # Friday
    assert hours.hours_for_day(table, date(2026, 12, 19)) == ["09:00", "18:00"]  # Saturday
    assert hours.hours_for_day(table, date(2026, 12, 20)) == ["09:00", "15:30"]  # Sunday
    assert hours.hours_for_day(table, date(2026, 12, 16)) == ["09:00", "15:30"]  # Wednesday


def test_are_other_lifts_fallback_and_vemdalen_note():
    are = [
        {"label": "VM8:an (Å22)", "start": "08:00", "end": "16:30"},
        {"label": "Other open lifts*", "start": "09:30", "end": "15:00"},
    ]
    assert hours.hours_for_day(are, date(2026, 12, 15)) == ["09:30", "15:00"]
    vemdalen = [
        {"label": "Daily", "start": "09:00", "end": "16:30"},
        {"label": "Note: 24 December", "start": "09:00", "end": "15:00"},
    ]
    assert hours.hours_for_day(vemdalen, date(2026, 12, 24)) == ["09:00", "15:00"]
    assert hours.hours_for_day(vemdalen, date(2026, 12, 23)) == ["09:00", "16:30"]


def test_all_open_lifts_row():
    assert hours.hours_for_day([{"label": "All open lifts", "start": "09:00", "end": "16:30"}], date(2027, 3, 1)) == ["09:00", "16:30"]
