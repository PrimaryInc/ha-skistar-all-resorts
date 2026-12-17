"""Parser tests against saved SkiStar pages (no Home Assistant needed)."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).parent
spec = importlib.util.spec_from_file_location(
    "skistar_scraper", ROOT.parent / "custom_components" / "skistar_all_resorts" / "scraper.py"
)
scraper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scraper)


def fixture(name: str) -> str:
    return (ROOT / "fixtures" / name).read_text(encoding="utf8")


@pytest.fixture(scope="module")
def tourist():
    return scraper.build_area(fixture("area_turistsentret.html"), fixture("pistmap.html"))


def test_items_found(tourist):
    kinds = {i["kind"] for i in tourist["items"]}
    assert kinds == {"lift", "slope"}
    assert len(tourist["items"]) > 30


def test_no_duplicate_ids():
    area = scraper.build_area(fixture("area_hogegga.html"), None)
    ids = [i["id"] for i in area["items"]]
    assert len(ids) == len(set(ids))


def test_lift_fields(tourist):
    lift = next(i for i in tourist["items"] if i["id"] == "l-283")
    assert lift["name"] == "Liekspressen"
    assert lift["number"] == "T1"
    assert lift["kind"] == "lift"
    assert isinstance(lift["open"], bool)


def test_slope_has_grade(tourist):
    slopes = [i for i in tourist["items"] if i["kind"] == "slope"]
    assert slopes and all(s["grade"] for s in slopes)


def test_map_and_points(tourist):
    assert tourist["map"]["url"].startswith("https://www.skistar.com/globalassets/")
    assert tourist["map"]["width"] > 1000 and tourist["map"]["height"] > 500
    lift = next(i for i in tourist["items"] if i["id"] == "l-283")
    assert lift["point"] == [248, 1040]


def test_weather(tourist):
    weather = tourist["weather"]
    assert weather["condition"]
    assert isinstance(weather["top"]["temperature"], float)
    assert "terrain" in weather["snow"]


def test_map_path_is_local(tourist):
    assert tourist["map_path"].startswith("/Lpv/PistMap")


def test_unrelated_page_returns_none():
    assert scraper.build_area("<html><body>nope</body></html>", None) is None


@pytest.mark.parametrize("path", ["//evil.example/x", "http://evil.example", ""])
def test_safe_path_rejects_foreign(path):
    assert scraper.safe_path(path) == ""


def test_hours_table_and_item_hours(tourist):
    assert tourist["hours_table"][0] == {"label": "4 Dec–12 Feb", "start": "09:00", "end": "15:30"}
    with_hours = [i for i in tourist["items"] if i.get("hours")]
    assert with_hours and all(i["hours"] == ["09:00", "15:30"] for i in with_hours)


def test_daily_table_for_hogegga():
    area = scraper.build_area(fixture("area_hogegga.html"), None)
    assert area["hours_table"] == [{"label": "Daily", "start": "09:00", "end": "15:30"}]


def test_parse_notice():


    parse_notice = scraper.parse_notice
    html = (Path(__file__).parent / "fixtures" / "notice_trysil.html").read_text(encoding="utf-8")
    assert parse_notice(html) == {
        "title": "Right now",
        "text": "T7 Trysilgondolen is delayed due to a technical issue.",
        "published": "Today 09:47",
        "issue": True,
    }
    # Pages with only the generic "could not load" alerts, or no alert, have no notice.
    assert parse_notice('<div class="c-alert c-alert--highlight"><h3 class="c-alert__heading">An error occured</h3><p class="c-alert__description">Could not load content.</p></div>') is None
    assert parse_notice("<html></html>") is None


def test_notice_is_issue():
    f = scraper.notice_is_issue
    assert f("T7 Trysilgondolen is delayed due to a technical issue.")
    assert f("T7 Trysilgondolen is closed due to wind.")
    assert f("T7 Trysilgondolen is not open today.")
    assert f("Gondola will open later than planned")
    assert not f("T7 Trysilgondolen is open")
    assert not f("T7 Trysilgondolen is running again")
    assert not f("The lift has reopened")


def test_parse_food():
    html = (Path(__file__).parent / "fixtures" / "food_trysil.html").read_text(encoding="utf-8")
    items = scraper.parse_food(html)
    assert len(items) == 2
    first = items[0]
    assert first["name"] == "Brasserie T"
    assert "steakhouse" in first["text"].lower()
    assert first["tags"] == ["Lunch", "Dinner", "Located at the slope", "Child-friendly", "Reservations"]
    assert first["phone"] == "+47 62 44 91 28"
    assert first["address"] == "Hotellevegen 1"  # the hidden "(Opens in new window)" label must not leak in
    assert first["lat"] == pytest.approx(61.3076, abs=1e-3)
    assert first["lon"] == pytest.approx(12.2442, abs=1e-3)
    assert first["facebook"] == "https://www.facebook.com/RadissonBluResortTrysil/"
    assert first["booking"] == "https://booking.caspeco.net/no_radtry/14?sectionIds=1"
    second = items[1]
    assert second["name"] == "Steakhouse T Fageråsen"
    assert second["phone"] is None  # this entry has no phone link
    assert second["facebook"] is None
    assert second["address"] == "Fageråsen"
    # No restaurant blocks on the page -> empty list, not an error.
    assert scraper.parse_food("<html><body>nothing here</body></html>") == []
