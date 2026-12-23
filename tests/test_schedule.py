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


VEMDALEN_AREAS = {
    "vemdalsskalet": "vemdalsskalet", "björnrike": "bjornrike", "klövsjö": "klovsjo",
    "storhogna": "klovsjo", "klövsjö/storhogna": "klovsjo",
}


def vemdalen():
    return schedule.parse_schedule((ROOT / "fixtures" / "schedule_vemdalen.html").read_text(encoding="utf8"), VEMDALEN_AREAS)


def test_vemdalen_windows():
    windows = vemdalen()
    assert kinds(windows) == ["late", "regular"]
    late = [w for w in windows if w["kind"] == "late"]
    assert {w["area"] for w in late} == {"vemdalsskalet", "bjornrike", "klovsjo"}
    assert all((w["start"], w["end"]) == ("09:00", "19:00") for w in late)
    bjorn = [w for w in late if w["area"] == "bjornrike"]
    assert [w["days"] for w in bjorn] == [[2, 4], [4], [2, 4]]
    # regular slope hours follow "other lifts" (selected lifts run later), then 16:30 for the late season
    assert hours.regular_hours(hours.for_area(windows, "bjornrike"), date(2026, 12, 20)) == ["09:00", "15:00"]
    assert hours.regular_hours(hours.for_area(windows, "bjornrike"), date(2027, 1, 30)) == ["09:00", "16:00"]
    assert hours.regular_hours(hours.for_area(windows, "bjornrike"), date(2027, 3, 1)) == ["09:00", "16:30"]
    assert hours.regular_hours(hours.for_area(windows, "bjornrike"), date(2027, 4, 15)) is None  # closed from 12 April
    assert hours.regular_hours(hours.for_area(windows, "vemdalsskalet"), date(2027, 4, 15)) == ["09:00", "16:30"]


def test_vemdalen_wednesday_evening_only_in_bjornrike():
    windows = vemdalen()
    when = datetime(2026, 12, 23, 17, 30)  # a Wednesday: Björnrike (Wed/Fri) has late lifts, the others do not
    assert hours.extra_window(hours.for_area(windows, "bjornrike"), when)["kind"] == "late"
    assert hours.extra_window(hours.for_area(windows, "vemdalsskalet"), when) is None
    assert hours.extra_window(hours.for_area(windows, "klovsjo"), when) is None
    lifts = [{"id": "l1", "kind": "lift", "open": True, "hours": ["09:00", "19:00"]},
             {"id": "s1", "kind": "slope", "open": True}]
    _, p = hours.annotate({"hours_table": [], "items": lifts}, when, windows, "bjornrike")
    assert p["s1"]["phase"] == "closed_for_day" and p["s1"]["window"] == "late"
    note = hours.active_note([p], lifts, windows, when, ["bjornrike"])
    assert note == {"kind": "late", "start": "09:00", "end": "19:00"}
    _, other = hours.annotate({"hours_table": [], "items": lifts}, when, windows, "klovsjo")
    assert other["s1"].get("window") == "later"  # a lift runs late, but no scheduled window: generic note


SALEN_AREAS = {
    "lindvallen": "lindvallen", "högfjället": "hogfjallet", "tandådalen": "tandadalen", "hundfjället": "hundfjallet",
}


def salen():
    return schedule.parse_schedule((ROOT / "fixtures" / "schedule_salen.html").read_text(encoding="utf8"), SALEN_AREAS)


def test_salen_selected_lifts_run_later():
    windows = salen()
    kinds = {w["kind"] for w in windows}
    assert {"regular", "late", "morning"} <= kinds
    # Lindvallen, a mid-January day: other lifts close 15:30, selected lifts 18:00
    day = date(2027, 1, 12)
    assert hours.regular_hours(hours.for_area(windows, "lindvallen"), day) == ["09:00", "15:30"]
    late = [w for w in hours.for_area(windows, "lindvallen") if w["kind"] == "late" and hours.window_applies(w, day)]
    assert late and late[0]["end"] == "18:00"


def test_salen_christmas_eve_is_short():
    windows = hours.for_area(salen(), "hogfjallet")
    assert hours.regular_hours(windows, date(2026, 12, 24)) == ["09:00", "14:00"]
    assert not [w for w in windows if w["kind"] == "late" and hours.window_applies(w, date(2026, 12, 24))]


ARE_AREAS = {"åre by": "are-by", "högzon": "are-hogzon", "björnen": "are-bjornen", "duved/tegefjäll": "duved"}


def are():
    return schedule.parse_schedule((ROOT / "fixtures" / "schedule_are.html").read_text(encoding="utf8"), ARE_AREAS)


def test_are_regular_and_late_hours():
    windows = are()
    jan, april = date(2027, 1, 12), date(2027, 3, 10)
    assert hours.regular_hours(hours.for_area(windows, "are-by"), jan) == ["09:30", "15:00"]
    assert hours.regular_hours(hours.for_area(windows, "are-by"), april) == ["09:00", "16:30"]
    assert hours.regular_hours(hours.for_area(windows, "are-by"), date(2026, 12, 24)) == ["09:30", "15:00"]
    late = [w for w in hours.for_area(windows, "are-by") if w["kind"] == "late" and hours.window_applies(w, april)]
    assert late and late[0]["end"] == "22:00"  # Bergbanan
    lit = [w for w in hours.for_area(windows, "are-bjornen") if w["kind"] == "late" and hours.window_applies(w, jan)]
    assert lit and lit[0]["end"] == "18:00"


def test_are_evening_skiing_not_wednesday_or_new_years_eve():
    windows = hours.for_area(are(), "are-by")
    evening = [w for w in windows if w["kind"] == "evening"]
    assert len(evening) == 1
    assert hours.window_applies(evening[0], date(2026, 12, 25))  # Friday
    assert not hours.window_applies(evening[0], date(2026, 12, 30))  # Wednesday
    assert not hours.window_applies(evening[0], date(2026, 12, 31))
    assert not hours.window_applies(evening[0], date(2027, 1, 4))
