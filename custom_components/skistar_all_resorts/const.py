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
    schedule: str | None = None, schedule_areas: dict[str, str] | None = None,
) -> dict:
    """Build a resort entry. Page paths follow SkiStar's site structure.

    `slopes` is the weather-and-slopes folder name ("weather-and-slopes" or, for Sälen, "weather-slopes").
    `single` is the slug of a resort that has one area served by the folder itself (Hemsedal).
    `food` is the "Food and entertainment" page's folder name, which SkiStar names
    differently per resort ("mat-och-noje" for Åre, "dine-and-nightlife" for Hemsedal).
    `schedule` is the folder name of the season opening-hours page ("opening-hours-lifts" or, for
    Hemsedal, "opening-hours"); None for resorts whose page layout isn't parsed yet.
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
        "schedule": f"{base}/{schedule}/SimpleView/" if schedule else None,
        # area names as the schedule page spells them (lower case) -> area slug, for windows that belong to one area
        "schedule_areas": schedule_areas or {},
    }


# resort key -> name, time zone, page paths and areas (slug -> display name).
RESORTS: dict[str, dict] = {
    "trysil": _resort("trysil", "Trysil", "Europe/Oslo", "winter-in-trysil", "weather-and-slopes", {
        "turistsentret": "Turistsenteret",
        "skihytta": "Skihytta",
        "hoyfjellssentretfagerasen": "Høyfjellssenteret / Fageråsen",
        "hogegga": "Høgegga",
    }, schedule="opening-hours-lifts"),
    "hemsedal": _resort("hemsedal", "Hemsedal", "Europe/Oslo", "winter-in-hemsedal", "weather-and-slopes", {
        "hemsedal": "Hemsedal",
    }, single="hemsedal", food="dine-and-nightlife", schedule="opening-hours"),
    "are": _resort("are", "Åre", "Europe/Stockholm", "winter-in-are", "weather-and-slopes", {
        "are-by": "Åre By",
        "are-hogzon": "Åre Högzon",
        "are-bjornen": "Åre Björnen",
        "duved": "Duved",
    }, food="mat-och-noje", schedule="opening-hours-lifts", schedule_areas={
        "åre by": "are-by", "högzon": "are-hogzon", "björnen": "are-bjornen", "duved/tegefjäll": "duved",
    }),
    "salen": _resort("salen", "Sälen", "Europe/Stockholm", "winter-in-salen", "weather-slopes", {
        "lindvallen": "Lindvallen",
        "hogfjallet": "Högfjället",
        "tandadalen": "Tandådalen",
        "hundfjallet": "Hundfjället",
    }, schedule="opening-hours-lifts", schedule_areas={
        "lindvallen": "lindvallen", "högfjället": "hogfjallet", "tandådalen": "tandadalen", "hundfjället": "hundfjallet",
    }),
    "vemdalen": _resort("vemdalen", "Vemdalen", "Europe/Stockholm", "winter-in-vemdalen", "weather-and-slopes", {
        "vemdalsskalet": "Vemdalsskalet",
        "bjornrike": "Björnrike",
        "klovsjo": "Klövsjö",
    }, schedule="opening-hours-lifts", schedule_areas={
        "vemdalsskalet": "vemdalsskalet", "björnrike": "bjornrike", "klövsjö": "klovsjo",
        "storhogna": "klovsjo", "klövsjö/storhogna": "klovsjo",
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
# Each pin: (name, (x, y), (latitude, longitude)[, area]); `area` names the area whose map the pin sits on
# (default: the first map). A restaurant goes to the nearest pin by GPS, as long as it is within
# FOOD_MAX_KM of one; others are left off the map.
FOOD_MAP_WIDTH = 1600
FOOD_MAX_KM = 0.9
FOOD_PINS: dict[str, list[tuple]] = {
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
    "hemsedal": [
        ("Hemsedal sentrum", (180, 942), (60.8630, 8.5510)),
        ("Fyri", (397, 833), (60.8608, 8.5346)),
        ("Stavkroa / O'Learys", (775, 905), (60.86245, 8.5205)),
        ("Skistua", (912, 792), (60.86017, 8.51728)),
        ("Hollvin", (1015, 768), (60.86022, 8.51451)),
        ("Lodgen / SkiStar Lodge", (1205, 912), (60.86256, 8.51535)),
        ("Skigaarden", (1143, 350), (60.85158, 8.48877)),
        ("Slopestyle Kitchen", (1143, 461), (60.85536, 8.49547)),
        ("Fjellkafeen", (660, 350), (60.8485, 8.5101)),
    ],
    "are": [
        ("Toppstugan", (957, 215), (63.4314, 13.0942), "are-by"),
        ("Hummelstugan", (1038, 520), (63.4111, 13.0818), "are-by"),
        ("Waffle hut", (738, 492), (63.41548, 13.06605), "are-by"),
        ("Rautjoxa / 720", (610, 425), (63.4162, 13.0412), "are-by"),
        ("Rödkullen", (178, 613), (63.40015, 12.97608), "are-by"),
        ("Åre By", (790, 868), (63.4000, 13.0715), "are-by"),
        ("Åre Torg", (1060, 863), (63.4012, 13.0870), "are-by"),
        ("Björnen Valletorget", (1100, 495), (63.3885, 13.1520), "are-bjornen"),
        ("Björnen Bagarstugan", (1007, 660), (63.38542, 13.14647), "are-bjornen"),
        ("Duved", (118, 758), (63.3965, 12.9235), "duved"),
    ],
    "salen": [
        ("Topprestaurang Snögubben", (837, 118), (61.15326, 13.17567), "lindvallen"),
        ("Söderåstorget", (190, 695), (61.1670, 13.1700), "lindvallen"),
        ("Experiumtorget", (400, 825), (61.1658, 13.1754), "lindvallen"),
        ("Valletorget", (630, 795), (61.1643, 13.1858), "lindvallen"),
        ("Gustavtorget", (1040, 735), (61.1618, 13.1895), "lindvallen"),
        ("Sälfjällstorget", (1500, 700), (61.1565, 13.2040), "lindvallen"),
        ("Högfjällshotellet", (522, 692), (61.1560, 13.1170), "hogfjallet"),
        ("Gammelgården", (297, 543), (61.1586, 13.1337), "hogfjallet"),
        ("Tandådalstorget", (1215, 795), (61.1757, 13.0010), "tandadalen"),
        ("Östra Tandådalstorget", (155, 505), (61.1799, 12.9907), "tandadalen"),
        ("Hundfjällstorget", (330, 790), (61.1779, 12.9596), "hundfjallet"),
        ("Valles Fäbod / Trollbäckstorget", (770, 725), (61.1780, 12.9670), "hundfjallet"),
        ("Topprestaurang Lyktan", (433, 243), (61.16941, 12.97455), "hundfjallet"),
    ],
    "vemdalen": [
        ("Skalspasset", (250, 575), (62.49281, 13.94468), "vemdalsskalet"),
        ("Hovdestugan", (418, 520), (62.48404, 13.95578), "vemdalsskalet"),
        ("Hovde", (800, 312), (62.4828, 13.9735), "vemdalsskalet"),
        ("Skalsfjället", (689, 107), (62.49884, 13.96399), "vemdalsskalet"),
        ("Björnvallen", (648, 880), (62.41585, 13.94972), "bjornrike"),
        ("Björnidet", (628, 708), (62.4205, 13.9555), "bjornrike"),
        ("Björnrike Torg", (1030, 845), (62.4169, 13.9659), "bjornrike"),
        ("Klövsjöfjäll", (545, 968), (62.50317, 14.17975), "klovsjo"),
        ("Katrinastugan", (375, 470), (62.49797, 14.16868), "klovsjo"),
        ("Storhogna", (1000, 308), (62.49438, 14.11286), "klovsjo"),
        ("Storhogna Högfjällshotell", (1570, 462), (62.5047, 14.09782), "klovsjo"),
    ],
}
