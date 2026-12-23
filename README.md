# SkiStar All Resorts for Home Assistant

Unofficial Home Assistant integration for every SkiStar winter resort: **Trysil, Hemsedal, Åre, Sälen and Vemdalen**.
Lifts, slopes, weather, snow depth, opening hours, piste maps, webcams and restaurant markers, plus a dashboard card
(`custom:skistar-resort-card`) with a zoomable map, coloured lifts and slopes, an EN | NO | SE switch and webcam viewer.

| Resort | Areas |
|---|---|
| Trysil | Turistsenteret, Skihytta, Høyfjellssenteret/Fageråsen, Høgegga |
| Hemsedal | Hemsedal |
| Åre | Åre By, Åre Högzon, Åre Björnen, Duved |
| Sälen | Lindvallen, Högfjället, Tandådalen, Hundfjället |
| Vemdalen | Vemdalsskalet, Björnrike, Klövsjö |

## Install (HACS / Marketplace)
1. HACS → ⋮ → **Custom repositories** → add this repository, category **Integration**.
2. Download **SkiStar All Resorts** and restart Home Assistant.
3. Settings → Devices & services → **Add integration** → *SkiStar All Resorts* → pick a resort, then its areas.
   

Manual install: copy `custom_components/skistar_all_resorts/` to `/config/custom_components/` and restart.

**Order matters:** download, restart Home Assistant, *add the integration* (step 3), hard-refresh your browser, and only then add the card.
The card file is served by the integration, so the card does not exist until the integration has been set up.

### Troubleshooting
**"Custom element doesn't exist: skistar-resort-card"**
1. Make sure Home Assistant was restarted after the download and that SkiStar All Resorts is listed under Settings → Devices & services (add it if not).
2. Hard-refresh the browser (Ctrl/Cmd+Shift+R). In the mobile app: Settings → Companion app → Debugging → Reset frontend cache.
3. Open `https://<your-home-assistant>/skistar_all_resorts_static/skistar-resort-card.js` while logged in. JavaScript means the card is served (it is a cache issue); a 404 means the integration is not set up or Home Assistant was not restarted.

## Dashboard
The card is registered automatically. Create a new view (Edit dashboard → **+** to add a view → ⋮ → **Edit in YAML**), clear
the box and paste this. Do **not** start the first line with a dash (`-`): the view editor expects one view, not a list.

```yaml
title: SkiStar
path: skistar
icon: mdi:ski
type: panel
cards:
  - type: custom:skistar-resort-card
    # default_resort: trysil        # optional; normally set with the star in the card
    # entry_id: <config entry id>   # optional; locks the card to one resort
    # resorts: [trysil, hemsedal]   # optional; only show these resorts in the card (viewers can also use the gear button)
    language: en              # en | nb | sv | auto
    show_language_switch: true
    show_cameras: true
    show_legend: true
    show_weather: true
    show_lists: true
    show_closed: false
```

**Choosing which resorts to show:** with two or more resorts set up, a **⚙** button next to the ★ opens a list of your resorts. Untick the ones you do not want; the choice is saved in that browser (at least one must stay ticked). Resorts are still *installed* in Settings → Devices & services; the ⚙ only hides or shows them in the card. You can also set a starting list with `resorts:` in the card YAML.

**Operational notifications:** when SkiStar publishes operational notices (for example a slope closed because of a competition or training), a banner called *Operational notifications* appears under the controls. Press a line to show just that lift or slope on the map and in the list, even if it is closed (the *Closed* pill stays off); press it again, or its row in the list, to hide it. Every line has the same layout: the lift or slope number, its name and the reason. When SkiStar's own message names the lift, the time it was published follows the reason in small grey text, and the lift is listed only once. The *Notices* pill (with the number of notices) hides or shows the whole banner; while the banner is hidden and there are notices waiting, the pill gets a yellow ring so you do not miss them. Lines are tight with a mouse and roomier on touch screens, and the small lift/slope badges all have the same width, so the text starts at the same place on every line. The banner is hidden when there is nothing to report.

**Food and drink:** fork-and-knife markers on every resort's piste maps show where you can eat. Markers sit next to the map's own food icons, so a marker shows the area rather than the exact building. The number on a marker is how many places are in that cluster; press it to see each place's description, tags (for example Lunch or Child-friendly) and links to call, open in Google Maps or visit its Facebook page. The markers are hidden by default to keep the map clear: switch on the *Restaurants* pill in the *Show* row to show them (the pill appears only when the resort has some, and starts off again after a page refresh). The list comes from SkiStar's public *Food and entertainment* page and is fetched once, so it adds no extra polling. Places without a known position, or too far from any marker, are not shown on the map. Lift and slope markers, numbers and colours are unchanged. Texts are available in English, Norwegian and Swedish.

**Show pills:** a row of toggle buttons under the resort controls decides what the card draws: *Closed*, *Lifts*, *Slopes*, *Cameras*, *Restaurants* and *Notices*. A lit pill is on. Switching off Lifts or Slopes hides those markers and their list, and the map grows to use the freed width on wide screens (up to 80% of the screen height, centred in the card), so you can get a clean map with just the piste map and, for example, the cameras. *Cameras* hides only the camera markers; the Cameras button still opens the live images. *Closed* adds closed lifts and slopes to the ones shown, so it is greyed out while both Lifts and Slopes are off. The pills wrap on iPhone and iPad, start with everything on except Restaurants, and are not remembered after a page refresh. A pill with nothing to do on the current map or resort (for example *Notices* when there are none, or *Closed* while Lifts and Slopes are both off) is dimmed and cannot be pressed, instead of disappearing, so the row looks the same for every resort. For the same reason the resort and area dropdowns have fixed widths (the area dropdown is dimmed for a resort with a single area, such as Hemsedal) and the map has the same shape for every resort.

**Full screen:** the ⛶ button in the map header enlarges the piste map to the whole window, which helps on iPad and desktop; ✕ or Esc closes it. Zoom, pan, markers, the camera and restaurant lists, and the *Show* pills (Lifts, Slopes, Cameras, Restaurants) all work in full screen.

If you already have a view and only want to add the card, use **Add card → Manual** and paste just the card:

```yaml
type: custom:skistar-resort-card
language: en
```

(Only if you edit the whole dashboard with the *Raw configuration editor* does the view go in the `views:` list, with the leading dash.)

One card shows every resort you have set up: pick it in the dropdown. Press the star next to the dropdown
(administrators only) to make the current resort the default for everyone; it can also be set with the
checkbox under Configure on each resort. The map key under the map explains the marker colours
(grey = closed for the season, faded = closed for today).

A yellow banner above the map lists problems, and only problems: SkiStar's "Right now" notice when it reports an issue
(for example a lift delayed by a technical issue), plus every lift or slope SkiStar lists as "Closed due to ..."
(technical issues, competition/training, preparation). With nothing to report there is no banner, and notices that only say
a lift is open again are ignored. Press a line in the banner to highlight that lift or slope on the map and in the lists (a closed one is shown on its own; "Show closed" stays off, and other closed lifts and slopes stay hidden). Press the same line again, or its list row, to hide it again. The banner starts hidden when the page loads; the *Notices* button, ringed in yellow while notices are waiting, shows it. Set `notices_start_hidden: false` in the card YAML (or untick the box in the visual editor) to have it showing at load instead. The same works everywhere: press any lift or slope in a list, or its marker on the map, to highlight it; press it again to remove the highlight (markers that share one spot step through them first). SkiStar publishes the notice text in English only; the heading and time are translated.

Lift and slope names always stay in SkiStar's original language. "Open" at SkiStar means open for the season;
the integration combines it with the area's opening hours (Europe/Oslo or Europe/Stockholm) to tell whether
a lift is running now. Slopes carry no hours of their own at SkiStar, so they follow the area's hours; for Trysil and Hemsedal the integration also reads SkiStar's season schedule (once a day) with the regular hours by date and the extra morning (corduroy), evening and non-stop windows. While a lift runs outside the regular hours, a blue note at the top says so (for example *Evening skiing until 19:00 · only lit slopes are open*), and slopes that SkiStar lists as open read *Open in the evening · lit slopes only* (or *Open early*, or *Open outside regular hours · some slopes only*) instead of *Closed for the day*; SkiStar does not say which slopes a lift serves, so the card cannot tell which ones are lit. On non-stop days at Hemsedal the slopes are running until the window ends. Where an area has no slope hours at all (Vemdalen), slopes follow their lifts: once every open lift is past its hours, the slopes show *Closed for the day*. In both lists, running lifts and slopes come first, then those open outside regular hours, then the ones opening later, closed for the day and closed. Resorts with a separate piste map per area (Åre, Sälen) get a map selector.
Webcams are listed automatically for each resort; they appear as markers on the map where a position is known
(hand-placed for Trysil; for others, cameras named after a lift code such as `(Å29)` are placed on that lift).

See `SkiStar-All-Resorts-Guide-EN-NO-SE.docx` for the guide in English, Norwegian and Swedish.

## Development
```bash
pip install pytest beautifulsoup4
python -m pytest -q tests
```
Parsing lives in `scraper.py` (pure functions, tested against saved pages from every resort in `tests/fixtures`);
opening hours in `hours.py`; the season schedule (regular, morning, evening and non-stop windows) in `schedule.py`; webcam placement in `cameras.py`; resorts and camera positions in `const.py`.
SkiStar has no official API: the pages may change without notice. Polling is kept low (every 10 minutes per selected area).
Not affiliated with SkiStar.

License: MIT (see `LICENSE`).
