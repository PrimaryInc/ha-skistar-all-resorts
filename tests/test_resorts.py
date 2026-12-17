"""Every SkiStar resort's saved pages parse, and webcams are read and placed."""

import importlib
from pathlib import Path
import sys
import types

import pytest

ROOT = Path(__file__).parent
FIXTURES = ROOT / "fixtures"
PKG_DIR = ROOT.parent / "custom_components" / "skistar_all_resorts"

# Load the integration's pure modules without importing Home Assistant (the package __init__ needs it).
package = types.ModuleType("sar")
package.__path__ = [str(PKG_DIR)]
sys.modules["sar"] = package
scraper = importlib.import_module("sar.scraper")
cameras = importlib.import_module("sar.cameras")
const = importlib.import_module("sar.const")
hours = importlib.import_module("sar.hours")

AREAS = ["are_are-by", "are_duved", "hemsedal_main", "salen_lindvallen", "salen_tandadalen", "trysil_hogegga", "vemdalen_bjornrike"]


def read(name):
    return (FIXTURES / name).read_text(encoding="utf8")


def build(key):
    return scraper.build_area(read(f"area_{key}.html"), read(f"pist_{key}.html"))


@pytest.mark.parametrize("key", AREAS)
def test_area_parses_with_map_hours_and_weather(key):
    area = build(key)
    assert area is not None
    kinds = {item["kind"] for item in area["items"]}
    assert kinds == {"lift", "slope"}
    assert area["map"]["width"] > 1000 and area["map"]["height"] == 1440
    assert sum(1 for item in area["items"] if item.get("point")) >= len(area["items"]) * 0.8
    assert area["hours_table"], "an opening-hours table is expected"
    assert "top" in area["weather"]
    assert all(item["id"] for item in area["items"]) and len({i["id"] for i in area["items"]}) == len(area["items"])


@pytest.mark.parametrize("key", AREAS)
def test_every_area_has_hours_on_a_typical_winter_day(key):
    from datetime import date

    area = build(key)
    assert hours.hours_for_day(area["hours_table"], date(2026, 12, 16)) is not None


def test_resort_table_is_consistent():
    assert set(const.RESORTS) == {"trysil", "hemsedal", "are", "salen", "vemdalen"}
    for key, resort in const.RESORTS.items():
        assert resort["base"].startswith(f"/en/ski-destinations/{key}/")
        assert resort["webcams"].endswith(f"/webcams-{key}/")
        assert resort["areas"]
        assert resort["tz"] in ("Europe/Oslo", "Europe/Stockholm")
        assert resort["food"].startswith(f"/en/ski-destinations/{key}/") and resort["food"].endswith("/")
    assert const.RESORTS["hemsedal"]["single"] == "hemsedal"
    # Åre and Hemsedal name their "Food and entertainment" page differently; everyone else uses the default.
    assert const.RESORTS["are"]["food"].endswith("/mat-och-noje/")
    assert const.RESORTS["hemsedal"]["food"].endswith("/dine-and-nightlife/")
    assert const.RESORTS["trysil"]["food"].endswith("/food-and-entertainment/")


def test_webcam_list_parses():
    trysil = scraper.parse_webcams(read("webcams_trysil.html"))
    assert [c["id"] for c in trysil] == ["39", "111", "144", "35", "110", "36", "37", "33"]
    assert trysil[0]["name"] == "Trysil Turistsenter"
    assert all(c["image"].isdigit() for c in trysil)
    are = scraper.parse_webcams(read("webcams_are.html"))
    assert len(are) == 10 and any("Å29" in c["name"] for c in are)


def test_trysil_cameras_use_hand_placed_points():
    areas = {"hogegga": build("trysil_hogegga")}
    placed = cameras.place_cameras("trysil", scraper.parse_webcams(read("webcams_trysil.html")), areas)
    first = placed[0]
    assert first["point"] == [215, 1112] and first["map"] == areas["hogegga"]["map"]["url"]


def test_are_cameras_are_placed_on_their_lift():
    areas = {"are-by": build("are_are-by")}
    placed = cameras.place_cameras("are", scraper.parse_webcams(read("webcams_are.html")), areas)
    by_name = {c["name"]: c for c in placed}
    gondola = next(c for name, c in by_name.items() if "Å34" in name)
    assert gondola["point"][0] > 0 and gondola["map"] == areas["are-by"]["map"]["url"]
    assert "point" in by_name["Åreskutan"]  # hand-placed summit camera
    assert "point" not in by_name["Förberget"]  # position unknown: listed in the dialog only


def test_hemsedal_single_area_path_and_cameras():
    areas = {"hemsedal": build("hemsedal_main")}
    placed = cameras.place_cameras("hemsedal", scraper.parse_webcams(read("webcams_hemsedal.html")), areas)
    assert any("point" in c for c in placed if "(F)" in c["name"] or "(I)" in c["name"])
