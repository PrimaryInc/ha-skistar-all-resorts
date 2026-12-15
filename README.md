# SkiStar All Resorts for Home Assistant

Unofficial Home Assistant integration for every SkiStar winter resort: **Trysil, Hemsedal, Åre, Sälen and Vemdalen**.
Lifts, slopes, weather, snow depth, opening hours, piste maps and webcams, plus a dashboard card
(`custom:skistar-resort-card`) with a zoomable map, coloured lifts and slopes, an EN | NO switch and webcam viewer.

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
   Add the integration again for each extra resort.

Manual install: copy `custom_components/skistar_all_resorts/` to `/config/custom_components/` and restart.

## Dashboard
The card is registered automatically. Add a view and card:

```yaml
- title: SkiStar
  path: skistar
  icon: mdi:ski
  type: panel
  cards:
    - type: custom:skistar-resort-card
      # entry_id: <config entry id>   # only needed with more than one resort
      language: en              # en | nb | auto
      show_language_switch: true
      show_cameras: true
      show_weather: true
      show_lists: true
      show_closed: false
```

Lift and slope names always stay in SkiStar's original language. "Open" at SkiStar means open for the season;
the integration combines it with the area's opening hours (Europe/Oslo or Europe/Stockholm) to tell whether
a lift is running now. Resorts with a separate piste map per area (Åre, Sälen) get a map selector.
Webcams are listed automatically for each resort; they appear as markers on the map where a position is known
(hand-placed for Trysil; for others, cameras named after a lift code such as `(Å29)` are placed on that lift).

See `SkiStar-All-Resorts-installasjon-NO.docx` for a Norwegian guide.

## Development
```bash
pip install pytest beautifulsoup4
python -m pytest -q tests
```
Parsing lives in `scraper.py` (pure functions, tested against saved pages from every resort in `tests/fixtures`);
opening hours in `hours.py`; webcam placement in `cameras.py`; resorts and camera positions in `const.py`.
SkiStar has no official API: the pages may change without notice. Polling is kept low (every 10 minutes per selected area).
Replace `OWNER` in `manifest.json` with the repository owner before publishing.
Not affiliated with SkiStar.
