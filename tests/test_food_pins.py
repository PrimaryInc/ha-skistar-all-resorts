"""Restaurant pins: every resort's pins are well-formed and are placed on the right map."""

import importlib
from pathlib import Path
import sys
import types

import pytest

PKG_DIR = Path(__file__).parent.parent / "custom_components" / "skistar_all_resorts"
package = types.ModuleType("sarfood")
package.__path__ = [str(PKG_DIR)]
sys.modules["sarfood"] = package
const = importlib.import_module("sarfood.const")
food = importlib.import_module("sarfood.food")


def _areas(resort: str) -> dict:
    """Pretend each area has its own 2400-px-wide map (Åre By and Högzon share one)."""
    areas = {k: {"map": {"url": f"map-{k}", "width": 2400}} for k in const.RESORTS[resort]["areas"]}
    if resort == "are":
        areas["are-hogzon"]["map"]["url"] = "map-are-by"
    return areas


def test_every_resort_has_pins():
    assert set(const.FOOD_PINS) == set(const.RESORTS)


@pytest.mark.parametrize("resort", sorted(const.FOOD_PINS))
def test_pins_are_well_formed(resort):
    names = [pin[0] for pin in const.FOOD_PINS[resort]]
    assert len(names) == len(set(names)), "pin names must be unique within a resort"
    for pin in const.FOOD_PINS[resort]:
        name, (x, y), (lat, lon) = pin[:3]
        assert 0 <= x <= const.FOOD_MAP_WIDTH and 0 <= y <= 1200, name
        assert 55 < lat < 66 and 8 < lon < 16, name
        if len(pin) > 3:
            assert pin[3] in const.RESORTS[resort]["areas"], f"{name}: unknown area {pin[3]}"


@pytest.mark.parametrize("resort", sorted(const.FOOD_PINS))
def test_places_land_on_their_pins_map(resort):
    places = []
    for i, pin in enumerate(const.FOOD_PINS[resort]):
        places.append({"name": f"place {i}", "lat": pin[2][0], "lon": pin[2][1]})
    placed = food.place_food(resort, places, _areas(resort))
    assert len(placed) == len(const.FOOD_PINS[resort])
    for out, pin in zip(placed, const.FOOD_PINS[resort]):
        area = pin[3] if len(pin) > 3 else next(iter(const.RESORTS[resort]["areas"]))
        assert out["map"] == _areas(resort)[area]["map"]["url"]
        assert out["point"] == [round(pin[1][0] * 1.5), round(pin[1][1] * 1.5)]  # 2400 / 1600
        assert len(out["places"]) >= 1


def test_far_or_unlocated_places_are_left_off():
    places = [
        {"name": "far away", "lat": 50.0, "lon": 10.0},
        {"name": "no gps", "lat": None, "lon": None},
    ]
    assert food.place_food("hemsedal", places, _areas("hemsedal")) == []


def test_multiple_maps_keep_their_own_pins():
    # Björnrike and Klövsjö are different maps of the Vemdalen resort.
    places = [{"name": "a", "lat": 62.41585, "lon": 13.94972}, {"name": "b", "lat": 62.49797, "lon": 14.16868}]
    placed = food.place_food("vemdalen", places, _areas("vemdalen"))
    assert {p["map"] for p in placed} == {"map-bjornrike", "map-klovsjo"}
