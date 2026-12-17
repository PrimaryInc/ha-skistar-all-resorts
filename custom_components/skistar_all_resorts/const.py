"""Constants for the SkiStar All Resorts integration."""

from __future__ import annotations

from datetime import timedelta

DOMAIN = "skistar_all_resorts"
ORIGIN = "https://www.skistar.com"
CONF_AREAS = "areas"
CONF_RESORT = "resort"
DEFAULT_SCAN_INTERVAL = timedelta(minutes=10)
REQUEST_TIMEOUT = 15
USER_AGENT = "HomeAssistant-SkiStarAllResorts/0.1"


def _resort(
    key: str, name: str, tz: str, season: str, slopes: str, areas: dict[str, str],
    single: str | None = None, food: str = "food-and-entertainment",
) -> dict:
    """Build a resort entry. Page paths follow SkiStar's site structure.

    `slopes` is the weather-and-slopes folder name ("weather-and-slopes" or, for Sälen, "weather-slopes").
    `single` is the slug of a resort that has one area served by the folder itself (Hemsedal).
    `food` is the "Food and entertainment" page's folder name, which SkiStar names
    differently per resort ("mat-och-noje" for Åre, "dine-and-nightlife" for Hemsedal).
    """
    base = f"/en/ski-destinations/{key}/{season}/{slopes}"
    return {
        "name": name,
        "tz": tz,
        "base": base,
        "areas": areas,
        "single": single,
        "webcams": f"{base}/webcams-{key}/",
        "food": f"/en/ski-destinations/{key}/{season}/{food}/",
    }


# resort key -> name, time zone, page paths and areas (slug -> display name).
RESORTS: dict[str, dict] = {
    "trysil": _resort("trysil", "Trysil", "Europe/Oslo", "winter-in-trysil", "weather-and-slopes", {
        "turistsentret": "Turistsenteret",
        "skihytta": "Skihytta",
        "hoyfjellssentretfagerasen": "Høyfjellssenteret / Fageråsen",
        "hogegga": "Høgegga",
    }),
    "hemsedal": _resort("hemsedal", "Hemsedal", "Europe/Oslo", "winter-in-hemsedal", "weather-and-slopes", {
        "hemsedal": "Hemsedal",
    }, single="hemsedal", food="dine-and-nightlife"),
    "are": _resort("are", "Åre", "Europe/Stockholm", "winter-in-are", "weather-and-slopes", {
        "are-by": "Åre By",
        "are-hogzon": "Åre Högzon",
        "are-bjornen": "Åre Björnen",
        "duved": "Duved",
    }, food="mat-och-noje"),
    "salen": _resort("salen", "Sälen", "Europe/Stockholm", "winter-in-salen", "weather-slopes", {
        "lindvallen": "Lindvallen",
        "hogfjallet": "Högfjället",
        "tandadalen": "Tandådalen",
        "hundfjallet": "Hundfjället",
    }),
    "vemdalen": _resort("vemdalen", "Vemdalen", "Europe/Stockholm", "winter-in-vemdalen", "weather-and-slopes", {
        "vemdalsskalet": "Vemdalsskalet",
        "bjornrike": "Björnrike",
        "klovsjo": "Klövsjö",
    }),
}

# Webcam marker positions on a resort's piste map: {resort: {webcam id: [x, y]}} in map pixels.
# Only Trysil's are placed by hand; for other resorts a camera whose name carries a lift code,
# e.g. "Kabinbanan (Å29) Bergstation", is placed on that lift. Others show in the camera list only.
# Hand-placed webcam positions in map-image pixels: {webcam id: [x, y]} or [x, y, "area-slug"]
# when the position belongs to the map of one specific area (resorts with several maps).
# Positions are approximate (matched from camera names to lifts); cameras not listed are
# placed from a lift code in their name, or only shown in the camera dialog.
CAMERA_POINTS: dict[str, dict[str, list]] = {
    "trysil": {
        "39": [215, 1112], "111": [398, 1260], "144": [605, 1378], "35": [1875, 680],
        "110": [1052, 267], "36": [2050, 395], "37": [360, 700], "33": [1385, 1324],
    },
    "hemsedal": {
        "129": [302, 201], "22": [1400, 1240], "21": [1690, 1380],
    },
    "are": {
        "77": [1498, 1100, "are-by"], "45": [1500, 930, "are-by"], "46": [1277, 290, "are-by"],
        "62": [1100, 380, "are-hogzon"], "48": [308, 1090, "duved"],
    },
    "salen": {
        "12": [596, 1110, "lindvallen"], "142": [1880, 1100, "lindvallen"], "11": [1830, 1215, "lindvallen"],
        "7": [1106, 850, "hogfjallet"], "3": [1892, 1240, "tandadalen"], "80": [250, 860, "tandadalen"],
        "2": [1018, 1135, "hundfjallet"],
    },
    "vemdalen": {
        "53": [1801, 1280, "bjornrike"], "106": [541, 750, "bjornrike"],
        "28": [2262, 950, "vemdalsskalet"], "31": [551, 870, "vemdalsskalet"],
        "109": [745, 1245, "klovsjo"], "108": [540, 1290, "klovsjo"],
    },
}


# Restaurant pins on a resort's piste map. Positions are hand-placed next to the map's own food icons,
# measured on a 1600-pixel-wide copy of the map (scaled to the real map size when used).
# Each pin: (name, (x, y), (latitude, longitude)). A restaurant goes to the nearest pin by GPS, as long
# as it is within FOOD_MAX_KM of one; others are left off the map. Only Trysil is placed so far.
FOOD_MAP_WIDTH = 1600
FOOD_MAX_KM = 0.9
FOOD_PINS: dict[str, list[tuple[str, tuple[int, int], tuple[float, float]]]] = {
    "trysil": [
        ("Skihytta", (291, 310), (61.30334, 12.19506)),
        ("Turistsenteret", (100, 775), (61.30760, 12.23930)),
        ("Radisson Blu Resort", (176, 886), (61.30747, 12.24416)),
        ("Eventyr", (155, 925), (61.31014, 12.24770)),
        ("Knettsetra", (556, 745), (61.31652, 12.21845)),
        ("Fageråsen / SkiStar Lodge", (1541, 488), (61.32890, 12.16361)),
        ("Høyfjellssenteret", (1437, 226), (61.32427, 12.15723)),
        ("Høgegga", (842, 953), (61.32820, 12.22299)),
    ],
}
