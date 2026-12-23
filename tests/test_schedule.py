"""Season opening-hours schedule: parsing saved pages and the slope phase rules."""

import importlib.util
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).parent
PKG = ROOT.parent / "custom_components" / "skistar_all_resorts"


def load(name):
    spec = importlib.util.spec_from_file_location(f"skistar_{name}", PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


schedule, hours = load("schedule"), load("hours")


def parsed(name):
    return schedule.parse_schedule((ROOT / "fixtures" / name).read_text(encoding="utf8"))


def kinds(windows):
    return sorted({w["kind"] for w in windows})


def test_trysil_windows():
    windows = parsed("schedule_trysil.html")
    assert kinds(windows) == ["evening", "morning", "regular"]
    evening = next(w for w in windows if w["kind"] == "evening")
    assert (evening["from"], evening["to"], evening["days"]) == ([12, 21], [4, 2], [0, 2, 4])
    assert (evening["start"], evening["end"]) == ("09:00", "19:00")
    assert [3, 24, 3, 24] in evening["except"] and [3, 26, 3, 26] in evening["except"]
    morning = [w for w in windows if w["kind"] == "morning"]
    assert [w["days"] for w in morning] == [[2, 5], [3, 4]]
    assert all([3, 25, 3, 26] in w["except"] for w in morning)


def test_hemsedal_windows():
    windows = parsed("schedule_hemsedal.html")
    assert kinds(windows) == ["evening", "morning", "nonstop", "regular"]
    nonstop = [w for w in windows if w["kind"] == "nonstop"]
    assert [w["days"] for w in nonstop] == [[0], [1, 2], [3]]
    assert all(w["end"] == "19:00" for w in nonstop)


def test_regular_hours_follow_the_season():
    trysil = parsed("schedule_trysil.html")
    assert hours.regular_hours(trysil, date(2026, 12, 15)) == ["09:00", "15:30"]
    assert hours.regular_hours(trysil, date(2026, 12, 24)) == ["09:00", "14:00"]
    assert hours.regular_hours(trysil, date(2027, 2, 13)) == ["09:00", "16:30"]  # the old table ended 12 Feb
    hemsedal = parsed("schedule_hemsedal.html")
    assert hours.regular_hours(hemsedal, date(2027, 2, 6)) == ["09:00", "16:30"]


def test_unreadable_page_gives_no_windows():
    assert schedule.parse_schedule("<html><body><p>nothing here</p></body></html>") == []


def area(lift_hours=("09:00", "19:00")):
    return {
        "hours_table": [{"label": "4 Dec–12 Feb", "start": "09:00", "end": "15:30"}],
        "items": [
            {"id": "l1", "kind": "lift", "open": True, "hours": list(lift_hours)},
            {"id": "l2", "kind": "lift", "open": True, "hours": ["09:00", "15:30"]},
            {"id": "l3", "kind": "lift", "open": True},  # a lift with no hours of its own
            {"id": "s1", "kind": "slope", "open": True},
            {"id": "s2", "kind": "slope", "open": False},
        ],
    }


def test_trysil_evening_tags_slopes_without_opening_them():
    windows = parsed("schedule_trysil.html")
    _, phases = hours.annotate(area(), datetime(2026, 12, 23, 17, 53), windows)  # a Wednesday
    assert phases["l1"]["phase"] == "running"
    assert phases["l2"]["phase"] == "closed_for_day"
    assert phases["s1"]["phase"] == "closed_for_day" and phases["s1"]["window"] == "evening"  # not claimed open
    assert phases["s2"]["phase"] == "closed"
    assert phases["l3"]["phase"] == "closed_for_day"  # only slopes get the evening treatment


def test_no_extra_window_on_other_days_or_without_running_lift():
    windows = parsed("schedule_trysil.html")
    _, tuesday = hours.annotate(area(), datetime(2026, 12, 22, 17, 53), windows)
    assert tuesday["s1"]["phase"] == "closed_for_day" and tuesday["s1"]["window"] == "later"  # no evening skiing that day
    quiet = area()
    quiet["items"][0]["hours"] = ["09:00", "15:30"]
    _, none_running = hours.annotate(quiet, datetime(2026, 12, 23, 17, 53), windows)
    assert none_running["s1"]["phase"] == "closed_for_day" and "window" not in none_running["s1"]
    _, excluded = hours.annotate(area(), datetime(2027, 3, 24, 17, 53), windows)  # no evening skiing that day
    assert excluded["s1"]["phase"] == "closed_for_day" and excluded["s1"]["window"] == "later"


def test_hemsedal_nonstop_keeps_slopes_running():
    windows = parsed("schedule_hemsedal.html")
    _, phases = hours.annotate(area(), datetime(2026, 12, 23, 17, 53), windows)  # Wednesday: non-stop
    assert phases["s1"]["phase"] == "running" and phases["s1"]["hours"] == ["09:00", "19:00"]
    assert phases["s1"]["phase"] in hours.PHASES_RUNNING


def test_without_a_schedule_nothing_changes():
    _, phases = hours.annotate(area(), datetime(2026, 12, 23, 17, 53))
    assert phases["s1"]["phase"] == "closed_for_day"


def test_note_while_a_window_is_active():
    windows = parsed("schedule_trysil.html")
    when = datetime(2026, 12, 23, 17, 53)
    a = area()
    _, phases = hours.annotate(a, when, windows)
    note = hours.active_note([phases], a["items"], windows, when)
    assert note == {"kind": "evening", "start": "09:00", "end": "19:00"}
    # no note on a day without evening skiing, or when no lift runs on its own hours
    tuesday = datetime(2026, 12, 22, 17, 53)
    _, p2 = hours.annotate(a, tuesday, windows)
    assert hours.active_note([p2], a["items"], windows, tuesday)["kind"] == "later"  # a generic note, not "evening"
    quiet = area()
    quiet["items"][0]["hours"] = ["09:00", "15:30"]
    _, p4 = hours.annotate(quiet, when, windows)
    assert hours.active_note([p4], quiet["items"], windows, when) is None
    hemsedal = parsed("schedule_hemsedal.html")
    _, p3 = hours.annotate(a, when, hemsedal)
    assert hours.active_note([p3], a["items"], hemsedal, when)["kind"] == "nonstop"


def vemdalen_like(lift_phases):
    """An area with no hours table and slopes that carry no hours; lifts as {id: (open, hours)}."""
    items = [{"id": f"l{i}", "kind": "lift", "open": o, "hours": h} for i, (o, h) in enumerate(lift_phases)]
    items += [{"id": "s1", "kind": "slope", "open": True}, {"id": "s2", "kind": "slope", "open": False}]
    return {"hours_table": [], "items": items}


def test_slopes_follow_lifts_when_the_area_has_no_hours():
    night = datetime(2026, 12, 23, 18, 35)
    _, p = hours.annotate(vemdalen_like([(True, ["09:00", "15:00"]), (True, ["09:00", "16:30"])]), night)
    assert p["s1"]["phase"] == "closed_for_day" and p["s2"]["phase"] == "closed"
    _, p = hours.annotate(vemdalen_like([(True, ["09:00", "15:00"]), (True, ["09:00", "19:00"])]), night)
    assert p["s1"]["phase"] == "open"  # a lift runs: slopes stay open
    _, p = hours.annotate(vemdalen_like([(True, ["09:00", "15:00"])]), datetime(2026, 12, 23, 7, 0))
    assert p["s1"]["phase"] == "opens_later" and p["s1"]["hours"] == ["09:00", "15:00"]
    _, p = hours.annotate(vemdalen_like([(False, None)]), night)  # lifts closed (weather etc.): no judgement
    assert p["s1"]["phase"] == "open"
    _, p = hours.annotate(vemdalen_like([]), night)
    assert p["s1"]["phase"] == "open"


def test_lifts_running_past_the_slope_hours_get_a_note():
    when = datetime(2026, 12, 23, 18, 35)
    a = area()  # table to 15:30, one lift runs to 19:00, no season schedule
    _, phases = hours.annotate(a, when)
    assert phases["s1"]["phase"] == "closed_for_day" and phases["s1"]["window"] == "later"
    note = hours.active_note([phases], a["items"], None, when)
    assert note == {"kind": "later", "start": "09:00", "end": "19:00"}
    _, quiet = hours.annotate(a, datetime(2026, 12, 23, 12, 0))
    assert "window" not in quiet["s1"] and hours.active_note([quiet], a["items"], None, datetime(2026, 12, 23, 12, 0)) is None
