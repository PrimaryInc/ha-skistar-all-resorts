/* SkiStar map card — served by the SkiStar integration (no manual resource needed).
 * Lift and slope names are always shown exactly as SkiStar publishes them.
 * Only the card's own labels are translated (language: en | nb | sv | auto). A small EN | NO | SE switch in the header
 * lets each viewer pick; the choice is remembered in that browser (set show_language_switch: false to hide it).
 *
 * Theming: override any --skistar-* variable with card-mod or a theme, e.g.
 *   card_mod: { style: ":host { --skistar-bg: #000; --skistar-lift: #8a4b0b; }" }
 */
const TEXT = {
  en: {
    title: "SkiStar", allAreas: "All areas", showClosed: "Show closed", showLifts: "Show lifts", showSlopes: "Show slopes", showCams: "Show cameras", showLabel: "Show", foodShort: "Restaurants", closedNeeds: "Turn on Lifts or Slopes first", noticeShort: "Notices", showNotices: "Show notifications", mapTitle: "Piste map", mapLabel: "Map area",
    lifts: "Lifts", slopes: "Slopes", open: "Open", closed: "Closed", openCount: (n) => `${n} running`,
    todayCount: (n) => `${n} open today`, until: (h) => `Running · until ${h}`, opensAt: (h) => `Opens ${h}`, closedDay: "Closed for the day", outsideHours: (k) => k === "evening" ? "Open in the evening · lit slopes only" : k === "morning" ? "Open early · selected slopes only" : "Open outside regular hours · some slopes only", extraNote: (k, h) => k === "nonstop" ? `Non-stop skiing until ${h}` : (k === "later" || k === "late") ? `Some lifts run until ${h}, outside the regular slope hours · only some slopes are open, see the lifts that are running` : `${k === "morning" ? "Corduroy morning" : "Evening skiing"} until ${h} · only ${k === "morning" ? "selected" : "lit"} slopes are open, see the lifts that are running`, hours: "Hours",
    pick: "Select a marker or a name in the lists.", noPosition: "SkiStar has no map position for this item.",
    none: (k) => `No ${k.toLowerCase()} to show.`, stale: "SkiStar data is not available right now.",
    missing: "Data is missing for one or more selected areas.",
    top: "Top", valley: "Valley", wind: "wind", gusts: "gusts", terrain: "Terrain", slope: "Slope", fresh: "New snow 24 h",
    fullScreen: "Full screen", fullScreenClose: "Close full screen", zoomOut: "Zoom out", zoomIn: "Zoom in", zoomReset: "Reset map zoom", noQueue: "No queue",
    noticeTitle: "Operational notifications", published: "Published", moreResorts: "More resorts: Settings → Devices & services → Add integration → SkiStar All Resorts.", legend: "Map key", keyGreen: "Green slope", keyBlue: "Blue slope", keyRed: "Red slope", keyBlack: "Black slope", keyLift: "Lift",
    keyClosed: "Closed (not open this season)", keyFaded: "Faded: closed for the day",
    cameras: "Cameras", camTitle: (n) => `Webcams in ${n}`, mapChoose: "Map", camClose: "Close", camChoose: "Choose camera", camMore: "See the cameras at SkiStar", camMarker: (n) => `Webcam: ${n}`,
    showFood: "Show restaurants", pickResorts: "Choose resorts to show", pickResortsTitle: "Resorts to show", pickResortsHint: "Saved in this browser. At least one resort must stay selected.", foodMarker: (n, c) => `Restaurants: ${n} (${c})`, foodTitle: (n, c) => `${n} · ${c} ${c === 1 ? "place" : "places"}`, foodCall: "Call", foodMap: "Google Maps", foodBook: "Book a table", foodTags: {},
  },
  nb: {
    title: "SkiStar", allAreas: "Alle områder", showClosed: "Vis stengte", showLifts: "Vis heiser", showSlopes: "Vis bakker", showCams: "Vis kameraer", showLabel: "Vis", foodShort: "Restauranter", closedNeeds: "Slå på Heiser eller Bakker først", noticeShort: "Driftsmeldinger", showNotices: "Vis driftsmeldinger", mapTitle: "Løypekart", mapLabel: "Kartområde",
    lifts: "Heiser", slopes: "Bakker", open: "Åpen", closed: "Stengt", openCount: (n) => `${n} i drift`,
    todayCount: (n) => `${n} åpne i dag`, until: (h) => `I drift · til ${h}`, opensAt: (h) => `Åpner ${h}`, closedDay: "Stengt for dagen", outsideHours: (k) => k === "evening" ? "Åpen på kvelden · kun opplyste løyper" : k === "morning" ? "Åpen tidlig · kun utvalgte løyper" : "Åpen utenfor ordinær tid · kun noen løyper", extraNote: (k, h) => k === "nonstop" ? `Non-stop-skiing til ${h}` : (k === "later" || k === "late") ? `Noen heiser går til ${h}, utenfor ordinær åpningstid for løypene · bare noen løyper er åpne, se heisene som går` : `${k === "morning" ? "Morgenåpent" : "Kveldsåpent"} til ${h} · kun ${k === "morning" ? "utvalgte" : "opplyste"} løyper er åpne, se heisene som går`, hours: "Åpningstid",
    pick: "Velg en markør eller et navn i listene.", noPosition: "SkiStar har ingen kartposisjon for dette punktet.",
    none: (k) => `Ingen ${k.toLowerCase()} i visningen.`, stale: "SkiStar-status er ikke tilgjengelig akkurat nå.",
    missing: "Status mangler for ett eller flere valgte områder.",
    top: "Topp", valley: "Dal", wind: "vind", gusts: "kast", terrain: "Terreng", slope: "Bakke", fresh: "Nysnø 24 t",
    fullScreen: "Fullskjerm", fullScreenClose: "Lukk fullskjerm", zoomOut: "Zoom ut", zoomIn: "Zoom inn", zoomReset: "Nullstill kartzoom", noQueue: "Ingen kø",
    noticeTitle: "Driftsmeldinger", published: "Publisert", moreResorts: "Flere skianlegg: Innstillinger → Enheter og tjenester → Legg til integrasjon → SkiStar All Resorts.", legend: "Tegnforklaring", keyGreen: "Grønn bakke", keyBlue: "Blå bakke", keyRed: "Rød bakke", keyBlack: "Svart bakke", keyLift: "Heis",
    keyClosed: "Stengt (ikke åpen denne sesongen)", keyFaded: "Svak farge: stengt for dagen",
    cameras: "Kameraer", camTitle: (n) => `Webkameraer i ${n}`, mapChoose: "Kart", camClose: "Lukk", camChoose: "Velg kamera", camMore: "Se kameraene hos SkiStar", camMarker: (n) => `Webkamera: ${n}`,
    showFood: "Vis restauranter", pickResorts: "Velg hvilke skisteder som vises", pickResortsTitle: "Skisteder som vises", pickResortsHint: "Lagres i denne nettleseren. Minst ett skisted må være valgt.", foodMarker: (n, c) => `Restauranter: ${n} (${c})`, foodTitle: (n, c) => `${n} · ${c} ${c === 1 ? "sted" : "steder"}`, foodCall: "Ring", foodMap: "Google Maps", foodBook: "Bestill bord",
    foodTags: { "Lunch": "Lunsj", "Dinner": "Middag", "Breakfast": "Frokost", "Located at the slope": "Ved bakken", "Child-friendly": "Barnevennlig", "Reservations": "Bordbestilling", "Open in summer": "Åpen om sommeren", "Takeaway": "Take away", "Delivery": "Levering" },
  },
  sv: {
    title: "SkiStar", allAreas: "Alla områden", showClosed: "Visa stängda", showLifts: "Visa liftar", showSlopes: "Visa backar", showCams: "Visa kameror", showLabel: "Visa", foodShort: "Restauranger", closedNeeds: "Slå på Liftar eller Backar först", noticeShort: "Driftinformation", showNotices: "Visa driftinformation", mapTitle: "Pistkarta", mapLabel: "Kartområde",
    lifts: "Liftar", slopes: "Backar", open: "Öppen", closed: "Stängd", openCount: (n) => `${n} i drift`,
    todayCount: (n) => `${n} öppna idag`, until: (h) => `I drift · till ${h}`, opensAt: (h) => `Öppnar ${h}`, closedDay: "Stängd för dagen", outsideHours: (k) => k === "evening" ? "Öppen på kvällen · endast belysta backar" : k === "morning" ? "Öppen tidigt · endast utvalda backar" : "Öppen utanför ordinarie tid · endast vissa backar", extraNote: (k, h) => k === "nonstop" ? `Non-stop-åkning till ${h}` : (k === "later" || k === "late") ? `Vissa liftar går till ${h}, utanför ordinarie öppettider för backarna · bara vissa backar är öppna, se liftarna som går` : `${k === "morning" ? "Morgonåkning" : "Kvällsåkning"} till ${h} · endast ${k === "morning" ? "utvalda" : "belysta"} backar är öppna, se liftarna som går`, hours: "Öppettider",
    pick: "Välj en markör eller ett namn i listorna.", noPosition: "SkiStar har ingen kartposition för den här punkten.",
    none: (k) => `Inga ${k.toLowerCase()} att visa.`, stale: "SkiStar-status är inte tillgänglig just nu.",
    missing: "Status saknas för ett eller flera valda områden.",
    top: "Topp", valley: "Dal", wind: "vind", gusts: "vindbyar", terrain: "Terräng", slope: "Backe", fresh: "Nysnö 24 h",
    fullScreen: "Helskärm", fullScreenClose: "Stäng helskärm", zoomOut: "Zooma ut", zoomIn: "Zooma in", zoomReset: "Återställ kartzoom", noQueue: "Ingen kö",
    noticeTitle: "Driftinformation", published: "Publicerad", moreResorts: "Fler skidorter: Inställningar → Enheter och tjänster → Lägg till integration → SkiStar All Resorts.", legend: "Teckenförklaring", keyGreen: "Grön backe", keyBlue: "Blå backe", keyRed: "Röd backe", keyBlack: "Svart backe", keyLift: "Lift",
    keyClosed: "Stängd (inte öppen denna säsong)", keyFaded: "Blek färg: stängd för dagen",
    cameras: "Kameror", camTitle: (n) => `Webbkameror i ${n}`, mapChoose: "Karta", camClose: "Stäng", camChoose: "Välj kamera", camMore: "Se kamerorna hos SkiStar", camMarker: (n) => `Webbkamera: ${n}`,
    showFood: "Visa restauranger", pickResorts: "Välj vilka skidorter som visas", pickResortsTitle: "Skidorter som visas", pickResortsHint: "Sparas i den här webbläsaren. Minst en skidort måste vara vald.", foodMarker: (n, c) => `Restauranger: ${n} (${c})`, foodTitle: (n, c) => `${n} · ${c} ${c === 1 ? "ställe" : "ställen"}`, foodCall: "Ring", foodMap: "Google Maps", foodBook: "Boka bord",
    foodTags: { "Lunch": "Lunch", "Dinner": "Middag", "Breakfast": "Frukost", "Located at the slope": "Vid backen", "Child-friendly": "Barnvänligt", "Reservations": "Bordsbokning", "Open in summer": "Öppet på sommaren", "Takeaway": "Avhämtning", "Delivery": "Leverans" },
  },
};
const REFRESH_MS = 60000;
// Webcams come from the integration (current snapshot ids change all the time); images load straight from SkiStar.
const CAM_BASE = "https://www.skistar.com";
const CAM_ICON = `<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M9 3 7.2 5H4a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-3.2L15 3H9Zm3 4.5A5 5 0 1 1 12 17.5a5 5 0 0 1 0-10Zm0 2A3 3 0 1 0 12 15.5a3 3 0 0 0 0-6Z"/></svg>`;
const LANG_KEY = "skistar-card-language";
const RESORT_KEY = "skistar-card-resort";
const RESORTS_KEY = "skistar-card-resorts";
// SkiStar publishes these notes in English only; known ones are translated when Norwegian is chosen.
const SV_NOTES = {
  "Partially open": "Delvis öppen", "Lower part is open": "Nedre delen är öppen", "Closed due to competition/training": "Stängd p.g.a. tävling/träning",
  "Closed due to preparation": "Stängd p.g.a. preparering", "Closed due to technical issues": "Stängd p.g.a. tekniskt fel", "Closed due to wind": "Stängd p.g.a. vind", "Light cloud cover": "Lätt molntäcke", "Cloudy": "Molnigt", "Overcast": "Mulet", "Clear": "Klart",
  "Snow": "Snö", "Light snow": "Lätt snöfall", "Rain": "Regn", "Fog": "Dimma", "Partly cloudy": "Delvis molnigt",
};
const NB_NOTES = {
  "Partially open": "Delvis åpen", "Lower part is open": "Nedre del er åpen", "Closed due to competition/training": "Stengt pga. konkurranse/trening",
  "Light cloud cover": "Lett skydekke", "Cloudy": "Overskyet", "Overcast": "Overskyet", "Closed due to preparation": "Stengt pga. preparering", "Closed due to technical issues": "Stengt pga. tekniske problemer", "Closed due to wind": "Stengt pga. vind", "Clear": "Klart", "Snow": "Snø", "Light snow": "Lett snø", "Rain": "Regn", "Fog": "Tåke", "Partly cloudy": "Delvis skyet",
};

const el = (tag, text, attrs = {}) => {
  const n = document.createElement(tag);
  if (text != null) n.textContent = text;
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  return n;
};
const heading = (item) => (item.number && item.number !== item.name ? `${item.number} · ${item.name}` : item.name);

const STYLE = `
:host { display:block; color:var(--skistar-text, #edf3fa); font:15px system-ui, sans-serif; }
* { box-sizing:border-box; }
[hidden] { display:none !important; }
button, select, input { font:inherit; color:inherit; }
button { cursor:pointer; }
.zoom button.level { min-width:52px; }
.lang { display:flex; }
.lang button { background:var(--panel); border:1px solid var(--stroke); min-height:38px; padding:6px 10px; font-weight:700; }
.lang button:first-child { border-radius:8px 0 0 8px; }
.lang button:last-child { border-radius:0 8px 8px 0; border-left:0; }
.lang button[aria-pressed="true"] { background:#356294; color:#fff; }
button:focus-visible, select:focus-visible, .canvas:focus-visible { outline:3px solid #66c1ff; outline-offset:2px; }
.board {
  --surface: var(--skistar-surface, #172536); --panel: var(--skistar-panel, #203247);
  --stroke: var(--skistar-stroke, #3e556e); --muted: var(--skistar-muted, #b4c8d9);
  --green: var(--skistar-open-text, #98ebac);
  background: var(--skistar-bg, #0e1927); border-radius: var(--ha-card-border-radius, 18px);
  padding: clamp(12px, 2vw, 28px); container-type: inline-size;
}
.header, .map-header, .filters { display:flex; justify-content:space-between; align-items:center; gap:12px; }
.header { margin-bottom:20px; flex-direction:column; align-items:stretch; gap:14px; }
.header .filters { justify-content:flex-start; flex-wrap:wrap; }
h1, h2, p { margin:0; }
h1 { font-size:clamp(24px, 3vw, 38px); }
h2 { font-size:18px; }
h2 small { font-size:12px; font-weight:600; color:var(--green); text-align:right; }
.weather, .message { color:var(--muted); margin-top:8px; line-height:1.55; }
.controls { display:flex; flex-direction:column; align-items:stretch; gap:14px; min-width:0; }
.extra { margin:12px 0 0; padding:7px 12px; border:1px solid #4a90d9; border-left-width:5px; border-radius:10px; background:rgba(74,144,217,.14); line-height:1.4; font-size:.9em; }
.notice { margin:12px 0 0; padding:8px 12px; border:1px solid #d9a441; border-left-width:5px; border-radius:10px; background:rgba(217,164,65,.14); line-height:1.5; }
.notice strong { display:block; margin-bottom:2px; font-size:.78em; letter-spacing:.04em; text-transform:uppercase; color:#f0c36b; }
.notice small { display:block; color:var(--muted); font-size:.82em; margin-top:1px; line-height:1.3; }
.notice-item { display:flex; align-items:flex-start; gap:7px; width:100%; margin:1px 0; padding:3px 6px; border:0; border-radius:6px; background:transparent; color:inherit; font:inherit; line-height:1.3; text-align:left; cursor:pointer; }
/* Mouse or trackpad (desktop): tighter lines. Touch screens keep the roomier tap size above. */
@media (pointer:fine) {
  .notice-item { gap:6px; margin:0; padding:1px 6px; line-height:1.25; }
}
.notice-item:hover, .notice-item:focus-visible { background:rgba(255,255,255,.1); outline:none; }
.notice-text { min-width:0; }
.notice-time { margin-left:.35em; color:var(--muted); font-size:.82em; white-space:nowrap; }
.notice-item b { flex:none; box-sizing:border-box; min-width:3.1em; /* same width for every code so the text lines up */ margin:.12em 0 0; padding:0 4px; font-size:.82em; line-height:1.45; border-radius:5px; background:rgba(217,164,65,.35); text-align:center; }
.message { margin:0 0 14px; }
.filters select, .filters label, .zoom button { background:var(--panel); border:1px solid var(--stroke); border-radius:8px; min-height:38px; padding:6px 9px; }
.filters label { display:flex; align-items:center; gap:8px; white-space:nowrap; }
.filters input { accent-color:#78c7fa; }
/* Fixed widths so the control row looks the same for every resort. */
.resort-select { width:9.5em; }
.filters select:not(.resort-select) { width:13.5em; max-width:100%; }
.filters select:disabled { opacity:.45; cursor:default; }
.star { background:var(--panel); border:1px solid var(--stroke); border-radius:8px; min-height:38px; min-width:38px; font-size:18px; color:inherit; cursor:pointer; }
.star.on { color:#ffd34d; }
.columns { display:grid; grid-template-columns:minmax(0, 2.7fr) minmax(148px, 1fr) minmax(138px, 1fr); gap:12px; align-items:stretch; }
.columns.lists-1 { grid-template-columns:minmax(0, 2.7fr) minmax(148px, 1fr); }
.columns.lists-0 { grid-template-columns:minmax(0, 1fr); }
.map, .list { min-width:0; background:var(--surface); border:1px solid var(--stroke); border-radius:12px; }
.map-header, .list h2 { padding:12px; }
.list h2 { display:flex; justify-content:space-between; align-items:center; gap:6px; }
.zoom { display:flex; flex-wrap:wrap; justify-content:flex-end; gap:4px; }
.map-header { flex-wrap:wrap; }
.map-select { font:inherit; color:inherit; background:var(--panel); border:1px solid var(--stroke); border-radius:8px; min-height:38px; padding:6px 9px; max-width:240px; }
.zoom button { min-width:36px; }
.fs-btn { background:var(--panel); border:1px solid var(--stroke); border-radius:8px; min-height:38px; min-width:38px; padding:6px 9px; font-size:17px; line-height:1; }
.pills { display:flex; flex-wrap:wrap; align-items:center; gap:6px; }
.pills-label { color:var(--muted); font-size:.85em; margin-right:2px; }
.pill { background:var(--panel); border:1px solid var(--stroke); border-radius:999px; min-height:38px; padding:6px 12px; white-space:nowrap; opacity:.72; }
.pill:disabled { opacity:.4; cursor:not-allowed; }
.pill.has-hidden { border-color:#ffd54a; box-shadow:0 0 0 2px #ffd54a, 0 0 8px 1px rgba(255,213,74,.55); opacity:1; }
.pill[aria-pressed="true"] { background:#356294; border-color:#78c7fa; color:#fff; opacity:1; }
.fs-pills { display:flex; flex-wrap:wrap; gap:6px; }
.fs { position:fixed; inset:0; z-index:8; display:flex; flex-direction:column; background:var(--skistar-bg, #0e1927); color:var(--skistar-text, #edf3fa);
  padding:max(8px, env(safe-area-inset-top)) max(8px, env(safe-area-inset-right)) max(8px, env(safe-area-inset-bottom)) max(8px, env(safe-area-inset-left));
  --surface: var(--skistar-surface, #172536); --panel: var(--skistar-panel, #203247); --stroke: var(--skistar-stroke, #3e556e); --muted: var(--skistar-muted, #b4c8d9); --green: var(--skistar-open-text, #98ebac); }
.fs[hidden] { display:none; }
.fs .map { flex:1; min-height:0; display:flex; flex-direction:column; }
.fs .canvas { flex:1; min-height:0; max-height:none; aspect-ratio:auto; display:flex; flex-direction:column; }
.fs .stage { flex:none; margin:auto 0; }
.canvas { position:relative; overflow:auto; overscroll-behavior:contain; max-height:var(--skistar-map-height, 70vh); aspect-ratio:1.65; display:flex; flex-direction:column; background:#182b40;
          cursor:grab; scrollbar-width:thin; scrollbar-color:#78c7fa #0e1927; touch-action:pan-x pan-y; }
.canvas { margin-inline:auto; }
.columns.lists-0 .canvas { max-height:var(--skistar-map-height-wide, 80vh); }
.canvas.dragging { cursor:grabbing; user-select:none; }
.canvas.dragging .pin { pointer-events:none; }
.canvas::-webkit-scrollbar { width:10px; height:10px; }
.canvas::-webkit-scrollbar-thumb { background:#78c7fa; border-radius:6px; border:2px solid #0e1927; }
.canvas::-webkit-scrollbar-track { background:#0e1927; }
.stage { position:relative; width:100%; flex:none; margin:auto 0; }
.stage img { width:100%; height:100%; display:block; object-fit:fill; pointer-events:none; }
.markers { position:absolute; inset:0; }
.pin { position:absolute; transform:translate(-50%, -50%); display:grid; place-items:center; min-width:26px; min-height:26px; padding:0 4px;
       border:2px solid #fff; border-radius:50%; box-shadow:0 2px 6px #0009; font-size:10px; font-weight:800; white-space:nowrap; }
.pin.lift { border-radius:6px; }
.badge, .pin { background:var(--skistar-default, #356294); color:#fff; }
.lift { background:var(--skistar-lift, #9b520d); }
.slope.green { background:var(--skistar-green, #176c3f); }
.slope.blue, .slope.blue-park { background:var(--skistar-blue, #1656a0); }
.slope.red { background:var(--skistar-red, #bb362c); }
.slope.black, .slope.black-park { background:var(--skistar-black, #202530); }
.pin.off:not(.closed) { filter:saturate(.8) brightness(.92); }
.pin.closed { background:#585b65; color:#fff; border-color:#d5dbe5; }
.cam { position:absolute; transform:translate(-50%, -50%); display:grid; place-items:center; min-width:22px; min-height:22px; padding:0 2px; border-radius:50%;
       background:#182b40; border:2px solid #a8d9ff; box-shadow:0 2px 5px #0009; font-size:11px; line-height:1; z-index:1; }
.cam:hover, .cam:focus-visible { transform:translate(-50%, -50%) scale(1.2); z-index:3; border-color:#fff; }
.canvas.dragging .cam, .canvas.dragging .food { pointer-events:none; }
.food { position:absolute; transform:translate(-50%, -50%); display:grid; place-items:center; min-width:26px; min-height:26px; padding:0 2px; border-radius:50%;
        background:#a93226; border:2px solid #fff; box-shadow:0 2px 5px #0009; font-size:13px; line-height:1; z-index:1; }
.food:hover, .food:focus-visible { transform:translate(-50%, -50%) scale(1.2); z-index:3; }
.food b { position:absolute; right:-8px; top:-8px; min-width:16px; height:16px; border-radius:999px; background:#fff; color:#a93226; font-size:10px; line-height:16px; text-align:center; }
.place { background:var(--panel, #1c2f4a); border:1px solid var(--stroke, #2c4466); border-radius:12px; padding:12px 14px; display:grid; gap:6px; }
.place h3 { margin:0; font-size:16px; }
.place p { margin:0; color:var(--muted, #b4c8d9); font-size:13.5px; line-height:1.45; }
.place .tags { display:flex; flex-wrap:wrap; gap:6px; }
.place .tags span { background:var(--surface, #14233a); border-radius:999px; padding:2px 9px; font-size:11.5px; color:var(--muted, #b4c8d9); }
.place .links { display:flex; flex-wrap:wrap; gap:6px 14px; }
.place .links a { font-weight:600; font-size:13px; text-decoration:none; }
.modal { position:fixed; inset:0; z-index:9; display:grid; place-items:center; padding:16px; background:#000b; }
.modal[hidden] { display:none; }
.modal-box { width:min(920px, 100%); max-height:100%; overflow:auto; background:var(--surface, #14233a); border:1px solid var(--stroke, #2c4466);
             border-radius:14px; padding:16px; display:grid; gap:12px; color:var(--skistar-text, #edf3fa); }
.modal-head { display:flex; align-items:center; justify-content:space-between; gap:12px; }
.modal-head h2 { margin:0; font-size:20px; }
.modal-box select, .modal-box button.close { font:inherit; color:inherit; background:var(--panel, #1c2f4a); border:1px solid var(--stroke, #2c4466); border-radius:8px; padding:8px 12px; }
.modal-box select { width:100%; }
.modal-box img { width:100%; height:auto; min-height:120px; display:block; border-radius:10px; background:#0006; }
.modal-box a { color:#9fd4ff; }
.cam-btn { display:inline-flex; align-items:center; gap:6px; }
.pin:hover, .pin:focus-visible, .pin.selected { z-index:2; transform:translate(-50%, -50%) scale(1.23); }
.pin.selected { outline:3px solid #ffd66b; outline-offset:1px; }
.detail { display:grid; align-content:center; gap:4px; padding:12px; min-height:65px; color:var(--muted); line-height:1.4; }
.detail strong { color:#fff; }
.legend { display:flex; flex-wrap:wrap; gap:6px 14px; padding:0 12px 12px; color:var(--muted); font-size:12px; }
.legend .key { display:inline-flex; align-items:center; gap:6px; }
.swatch { display:inline-block; width:14px; height:14px; border-radius:50%; border:2px solid #fff; box-sizing:border-box; background:var(--skistar-default, #356294); }
.swatch.lift { border-radius:4px; }
.swatch.closed { background:#585b65; border-color:#d5dbe5; }
.swatch.faded { background:#176c3f; opacity:.55; }
.list { display:flex; flex-direction:column; height:0; min-height:100%; }
.list ul { flex:1 1 0; min-height:0; overflow:auto; list-style:none; margin:0; padding:0 7px 7px; }
.list li + li { margin-top:4px; }
.row { display:flex; align-items:center; gap:8px; text-align:left; background:var(--panel); width:100%; min-height:49px; padding:6px; border:1px solid transparent; border-radius:8px; }
.row:hover, .row[aria-pressed="true"] { border-color:#ffd66b; }
.badge { display:grid; place-items:center; min-width:30px; min-height:30px; border-radius:6px; font-size:12px; font-weight:750; }
.row-body { display:grid; gap:1px; min-width:0; overflow-wrap:break-word; }
.row-body small { color:var(--muted); }
.row-body .open { color:var(--green); }
.row-body .later { color:#ffd66b; }
.row.off .badge { opacity:.55; }
.empty { padding:10px 12px 16px; color:var(--muted); }
/* Layout follows the card's own width (works in narrow dashboard columns, not just on phones). */
@container (max-width:810px) {
  .columns { grid-template-columns:repeat(2, minmax(0, 1fr)); }
  .columns.lists-1, .columns.lists-0 { grid-template-columns:minmax(0, 1fr); }
  .map { grid-column:1 / -1; }
  .list { height:auto; min-height:0; }
  .list ul { flex:none; max-height:40vh; }
}
@container (max-width:560px) {
  .columns, .columns.lists-1, .columns.lists-0 { grid-template-columns:minmax(0, 1fr); }
  .list h2 { flex-wrap:wrap; }
  .list { height:auto; min-height:0; }
  .list ul { flex:none; max-height:50vh; }
  .header { margin-bottom:12px; }
  .filters { flex-wrap:wrap; }
}
`;

class SkiStarMapCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._area = "";
    this._zoom = 1;
    this._selected = "";
    this._forced = "";
    this._closed = false;
    this._kinds = { lift: true, slope: true };
    this._camsOn = true;
    this._rows = new Map();
    this._markers = new Map();
    this._items = new Map();
  }

  static getConfigElement() { return document.createElement("skistar-resort-card-editor"); }
  static getStubConfig() { return { language: "en", show_language_switch: true, show_cameras: true, show_legend: true, show_weather: true, show_lists: true, show_closed: false, notices_start_hidden: true }; }
  getCardSize() { return 12; }

  setConfig(config) {
    this._config = { language: "en", show_language_switch: true, show_cameras: true, show_legend: true, show_weather: true, show_lists: true, show_closed: false, notices_start_hidden: true, ...config };
    this._closed = !!this._config.show_closed;
    // notices_start_hidden (default true): the banner starts hidden; the yellow-ringed Notices pill brings it back.
    this._noticeOn = !this._config.notices_start_hidden;
    this._build();
    this._render();
    if (this._hass) this._load();
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) this._start();
  }

  connectedCallback() { if (this._hass) this._start(); }
  disconnectedCallback() { clearInterval(this._timer); this._timer = null; if (this._fsOpen) this._closeFull(); if (this._modal && !this._modal.hidden) this._closeCamera(); if (this._foodModal && !this._foodModal.hidden) this._closeFood(); if (this._pickModal && !this._pickModal.hidden) this._closePick(); }

  _start() {
    if (this._timer) return;
    this._load();
    this._timer = setInterval(() => this._load(), REFRESH_MS);
  }

  async _load() {
    try {
      if (!this._config?.entry_id) await this._loadResorts();
      const msg = { type: "skistar_all_resorts/data" };
      const id = this._config?.entry_id || this._entryId;
      if (id) msg.entry_id = id;
      this._data = await this._hass.callWS(msg);
      this._error = false;
    } catch (e) {
      this._error = true;
    }
    this._render();
  }

  async _loadResorts() {
    try {
      this._resorts = await this._hass.callWS({ type: "skistar_all_resorts/resorts" });
    } catch (e) { this._resorts = this._resorts || []; }
    // Resorts shown: the viewer's own choice (⚙ button, kept in this browser), else the card's `resorts:` list, else all set up.
    this._allResorts = this._resorts;
    let only = Array.isArray(this._config?.resorts) ? this._config.resorts : [];
    try {
      const mine = JSON.parse(localStorage.getItem(RESORTS_KEY) || "null");
      if (Array.isArray(mine) && mine.length) only = mine;
    } catch (e) { /* ignore */ }
    if (only.length) {
      const kept = this._resorts.filter((r) => only.includes(r.key));
      if (kept.length) this._resorts = kept;
    }
    let saved = null;
    try { saved = sessionStorage.getItem(RESORT_KEY); } catch (e) { /* ignore */ }
    const ids = this._resorts.map((r) => r.entry_id);
    if (!ids.includes(this._entryId)) {
      const preset = (this._resorts.find((r) => r.key === this._config?.default_resort) || this._resorts.find((r) => r.default))?.entry_id;
      this._entryId = ids.includes(saved) ? saved : preset || ids[0] || "";
    }
    this._fillResorts();
    if (this._pickBtn) this._pickBtn.hidden = (this._allResorts || []).length < 2 || !!this._config?.entry_id;
  }

  _buildPickModal() {
    const t = this._t;
    this._pickModal = el("div", null, { class: "modal", hidden: "", role: "dialog", "aria-modal": "true", "aria-label": t.pickResortsTitle });
    const box = el("div", null, { class: "modal-box" });
    const head = el("div", null, { class: "modal-head" });
    const close = el("button", t.camClose, { type: "button", class: "close" });
    close.addEventListener("click", () => this._closePick());
    head.append(el("h2", t.pickResortsTitle), close);
    this._pickList = el("div", null, { style: "display:grid;gap:8px;margin:8px 0" });
    box.append(head, this._pickList, el("p", t.pickResortsHint, { class: "weather" }));
    this._pickModal.append(box);
    this._pickModal.addEventListener("click", (ev) => { if (ev.target === this._pickModal) this._closePick(); });
    this._onPickKey = (ev) => { if (ev.key === "Escape" && !this._pickModal.hidden) this._closePick(); };
  }

  _openPick() {
    const all = this._allResorts || [];
    const shown = new Set((this._resorts || []).map((r) => r.key));
    this._pickList.replaceChildren(...all.map((r) => {
      const label = el("label", r.name, { style: "display:flex;gap:10px;align-items:center;min-height:38px" });
      const box = el("input", null, { type: "checkbox" });
      box.checked = shown.has(r.key);
      box.addEventListener("change", () => {
        const boxes = [...this._pickList.querySelectorAll("input")];
        if (!boxes.some((b) => b.checked)) { box.checked = true; return; }
        const keys = all.filter((_, i) => boxes[i].checked).map((x) => x.key);
        try {
          if (keys.length === all.length) localStorage.removeItem(RESORTS_KEY);
          else localStorage.setItem(RESORTS_KEY, JSON.stringify(keys));
        } catch (e) { /* ignore */ }
        this._applyResortChoice();
      });
      label.prepend(box);
      return label;
    }));
    this._pickModal.hidden = false;
    document.addEventListener("keydown", this._onPickKey);
    this._pickModal.querySelector("button.close").focus();
  }

  _closePick() {
    this._pickModal.hidden = true;
    document.removeEventListener("keydown", this._onPickKey);
    this._pickBtn?.focus();
  }

  async _applyResortChoice() {
    await this._loadResorts();
    this._load();
  }

  _fillResorts() {
    if (!this._resortSelect) return;
    const list = this._config?.entry_id ? [] : this._resorts || [];
    this._resortSelect.replaceChildren(...list.map((r) => el("option", r.name, { value: r.entry_id })));
    this._resortSelect.value = this._entryId || "";
    this._resortSelect.hidden = list.length < 2;
    if (this._hint) {
      // Only one resort set up: tell the user how to add the others.
      this._hint.textContent = this._t.moreResorts;
      this._hint.hidden = !(list.length === 1 && !this._config?.entry_id && (this._allResorts || []).length < 2);
    }
    if (this._star) {
      const cur = list.find((r) => r.entry_id === this._entryId);
      this._star.hidden = list.length < 2;
      this._star.textContent = cur?.default ? "★" : "☆";
      this._star.title = cur?.default ? "Default resort" : "Set as default resort";
      this._star.classList.toggle("on", !!cur?.default);
    }
  }

  _pickResort(id) {
    this._entryId = id;
    try { sessionStorage.setItem(RESORT_KEY, id); } catch (e) { /* ignore */ }
    this._area = ""; this._selected = ""; this._forced = ""; this._mapChoice = ""; this._data = null;
    this._build();
    this._render();
    this._load();
  }

  get _lang() {
    let chosen = null;
    try { chosen = localStorage.getItem(LANG_KEY); } catch (e) { /* storage may be blocked */ }
    if (chosen !== "en" && chosen !== "nb" && chosen !== "sv") {
      chosen = this._config?.language;
      if (chosen === "auto") { const l = this._hass?.language || ""; chosen = /^(nb|no|nn)\b/i.test(l) ? "nb" : /^sv\b/i.test(l) ? "sv" : "en"; }
    }
    return chosen === "nb" || chosen === "sv" ? chosen : "en";
  }

  get _t() { return TEXT[this._lang]; }

  _setLang(lang) {
    try { localStorage.setItem(LANG_KEY, lang); } catch (e) { /* ignore */ }
    this._build();
    this._render();
  }

  _note(text) { const map = { nb: NB_NOTES, sv: SV_NOTES }[this._lang]; return map ? map[text] || text : text; }

  _build() {
    if (this._fsOpen) this._closeFull();
    const t = this._t;
    this._zoom = 1;
    this._body = el("section", null, { class: "board" });
    const header = el("div", null, { class: "header" });
    this._header = header;
    const titleBox = el("div");
    this._title = el("h1");
    this._weather = el("p", null, { class: "weather" });
    titleBox.append(this._title, this._weather);
    const filters = el("div", null, { class: "filters" });
    this._resortSelect = el("select", null, { "aria-label": "Resort", class: "resort-select" });
    this._resortSelect.addEventListener("change", () => this._pickResort(this._resortSelect.value));
    this._star = el("button", "☆", { type: "button", class: "star", "aria-label": "Set as default resort" });
    this._star.addEventListener("click", async () => {
      try {
        await this._hass.callWS({ type: "skistar_all_resorts/set_default", entry_id: this._entryId });
        // Updating the setting reloads the entries for a moment: show the star now, refresh the list later.
        this._resorts = (this._resorts || []).map((r) => ({ ...r, default: r.entry_id === this._entryId }));
        this._fillResorts();
        setTimeout(() => this._loadResorts(), 4000);
      } catch (e) { this._star.title = "Only administrators can change the default"; }
    });
    this._pickBtn = el("button", "⚙", { type: "button", class: "star", "aria-label": t.pickResorts, title: t.pickResorts });
    this._pickBtn.addEventListener("click", () => this._openPick());
    this._pickBtn.hidden = (this._allResorts || []).length < 2 || !!this._config?.entry_id;
    this._fillResorts();
    this._select = el("select", null, { "aria-label": t.allAreas });
    this._select.addEventListener("change", () => { this._area = this._select.value; this._selected = ""; this._render(); });
    this._foodOn = this._foodOn === true;
    // One row of "Show ..." pills: closed, lifts, slopes, cameras, restaurants. A pill that is off hides that layer.
    this._pillSets = [];
    const pills = this._makePills(["closed", "lift", "slope", "cam", "food", "notice"], "pills", false);
    const lang = el("div", null, { class: "lang", role: "group", "aria-label": "Language" });
    for (const [code, caption] of [["en", "EN"], ["nb", "NO"], ["sv", "SE"]]) {
      const b = el("button", caption, { type: "button", "aria-pressed": String(this._lang === code) });
      b.addEventListener("click", () => { if (this._lang !== code) this._setLang(code); });
      lang.append(b);
    }
    lang.hidden = this._config.show_language_switch === false;
    filters.append(this._resortSelect, this._star, this._pickBtn, this._select, lang);
    this._hint = el("p", null, { class: "weather more-resorts" });
    // Controls and the notification box are siblings so a wide card can put them side by side.
    const controls = el("div", null, { class: "controls" });
    controls.append(filters, pills, this._hint);
    header.append(titleBox, controls);

    const columns = el("div", null, { class: "columns" });
    const mapColumn = el("section", null, { class: "map" });
    this._mapColumn = mapColumn;
    const mapHeader = el("div", null, { class: "map-header" });
    const zoomControls = el("div", null, { class: "zoom" });
    for (const [caption, label, change] of [["−", t.zoomOut, -0.5], ["1:1", t.zoomReset, 0], ["+", t.zoomIn, 0.5]]) {
      const button = el("button", caption, { type: "button", "aria-label": label });
      if (!change) { button.classList.add("level"); this._zoomLabel = button; }
      button.addEventListener("click", () => this._setZoom(change ? this._zoom + change : 1));
      zoomControls.append(button);
    }
    const mapTools = el("div", null, { class: "zoom" });
    this._camButton = el("button", null, { type: "button", class: "cam-btn", "aria-label": t.cameras });
    this._camButton.innerHTML = `${CAM_ICON}<span></span>`;
    this._camButton.lastChild.textContent = t.cameras;
    this._camButton.addEventListener("click", () => this._openCamera());
    this._camButton.hidden = true;
    this._mapSelect = el("select", null, { "aria-label": t.mapChoose, class: "map-select" });
    this._mapSelect.hidden = true;
    this._mapSelect.addEventListener("change", () => { this._mapChoice = this._mapSelect.value; this._selected = ""; this._render(); });
    this._fsPills = this._makePills(["lift", "slope", "cam", "food"], "fs-pills", false);
    this._fsPills.hidden = true;
    this._fsButton = el("button", "⛶", { type: "button", class: "fs-btn", "aria-label": t.fullScreen, title: t.fullScreen });
    this._fsButton.addEventListener("click", () => (this._fsOpen ? this._closeFull() : this._openFull()));
    mapTools.append(this._mapSelect, this._fsPills, this._camButton, zoomControls, this._fsButton);
    mapHeader.append(el("h2", t.mapTitle), mapTools);
    this._canvas = el("div", null, { class: "canvas", tabindex: "0", "aria-label": t.mapLabel });
    this._stage = el("div", null, { class: "stage" });
    this._attachMapInput();
    this._image = el("img", null, { alt: "", draggable: "false" });
    this._markerLayer = el("div", null, { class: "markers" });
    this._stage.append(this._image, this._markerLayer);
    this._canvas.append(this._stage);
    this._detail = el("div", t.pick, { class: "detail", "aria-live": "polite" });
    const legend = el("div", null, { class: "legend", role: "group", "aria-label": t.legend });
    for (const [cls, label] of [["slope green", t.keyGreen], ["slope blue", t.keyBlue], ["slope red", t.keyRed], ["slope black", t.keyBlack], ["lift", t.keyLift], ["closed", t.keyClosed], ["faded", t.keyFaded]]) {
      legend.append(el("span", null, { class: "key" }));
      legend.lastChild.append(el("i", null, { class: `swatch ${cls}` }), document.createTextNode(label));
    }
    legend.hidden = this._config.show_legend === false;
    mapColumn.append(mapHeader, this._canvas, this._detail, legend);
    this._lists = { lift: el("section", null, { class: "list" }), slope: el("section", null, { class: "list" }) };
    columns.append(mapColumn, this._lists.lift, this._lists.slope);
    this._columns = columns;
    this._message = el("p", null, { role: "status", class: "message" });
    this._buildModal();
    this._buildFoodModal();
    this._buildPickModal();
    this._fs = el("div", null, { class: "fs", hidden: "" });
    this._onFsKey = (ev) => {
      if (ev.key !== "Escape" || !this._fsOpen) return;
      if ([this._modal, this._foodModal, this._pickModal].some((m) => m && !m.hidden)) return;
      this._closeFull();
    };
    this._extra = el("div", null, { class: "extra", role: "status" });
    this._extra.hidden = true;
    this._notice = el("div", null, { class: "notice", role: "status" });
    this._notice.hidden = true;
    this._body.append(header, this._extra, this._notice, this._message, columns);
    const style = el("style");
    style.textContent = STYLE;
    this.shadowRoot.replaceChildren(style, this._body, this._modal, this._foodModal, this._pickModal, this._fs);
    this._sig = null;
    this._lastMapUrl = "";
  }

  // Zoom keeping a focal point (canvas pixel coords; default = centre) fixed on screen.
  _pillSpecs() {
    const t = this._t;
    return {
      closed: { icon: "🔒", text: t.closed, full: t.showClosed, get: () => this._closed, set: (v) => { this._closed = v; } },
      lift: { icon: "🚡", text: t.lifts, full: t.showLifts, get: () => this._kinds.lift !== false, set: (v) => this._setKind("lift", v) },
      slope: { icon: "⛷️", text: t.slopes, full: t.showSlopes, get: () => this._kinds.slope !== false, set: (v) => this._setKind("slope", v) },
      cam: { icon: "📷", text: t.cameras, full: t.showCams, get: () => this._camsOn !== false, set: (v) => { this._camsOn = v; } },
      notice: { icon: "🔔", text: t.noticeShort, full: t.showNotices, get: () => this._noticeOn !== false, set: (v) => { this._noticeOn = v; } },
      food: { icon: "🍴", text: t.foodShort, full: t.showFood, get: () => this._foodOn === true, set: (v) => { this._foodOn = v; } },
    };
  }

  // A row of toggle pills (same buttons on iPhone, iPad and desktop; they wrap). Each keeps its state in the card.
  _makePills(keys, cls, withLabel) {
    const specs = this._pillSpecs();
    const wrap = el("div", null, { class: cls, role: "group", "aria-label": this._t.showLabel });
    if (withLabel) wrap.append(el("span", this._t.showLabel, { class: "pills-label" }));
    const buttons = new Map();
    for (const key of keys) {
      const spec = specs[key];
      const b = el("button", `${spec.icon} ${spec.text}`, { type: "button", class: "pill", "aria-label": spec.full, title: spec.full, "aria-pressed": String(!!spec.get()) });
      b.addEventListener("click", () => { spec.set(!spec.get()); this._render(); });
      buttons.set(key, { b, spec });
      wrap.append(b);
    }
    this._pillSets.push(buttons);
    return wrap;
  }

  _syncFs() {
    if (!this._fsPills) return;
    for (const buttons of this._pillSets || []) {
      for (const [key, { b, spec }] of buttons) {
        // Closed only adds closed items to the Lifts and Slopes layers: nothing to add when both are off.
        const idle = key === "closed" && this._kinds.lift === false && this._kinds.slope === false;
        b.disabled = idle;
        b.title = idle ? this._t.closedNeeds : spec.full;
        b.setAttribute("aria-pressed", String(!!spec.get() && !idle));
        // Cameras / Restaurants stay in the row (dimmed) when this map has none, so the row does not move.
        if ((key === "food" && !this._hasFood) || (key === "cam" && !this._hasCams)) {
          b.disabled = true;
          b.setAttribute("aria-pressed", "false");
        } else if (key === "food" || key === "cam") b.disabled = false;
        if (key === "notice") {
          // Count of current notices on the pill; dimmed (not removed) when there are none, so the row stays put.
          const n = this._noticeCount || 0;
          b.textContent = `${spec.icon} ${spec.text}${n ? ` ${n}` : ""}`;
          b.disabled = !n;
          if (!n) b.setAttribute("aria-pressed", "false");
          // Yellow ring only when there are notices and they are hidden, so it is clear something is waiting.
          b.classList.toggle("has-hidden", n > 0 && this._noticeOn === false);
        }
      }
    }
    this._fsPills.hidden = !this._fsOpen;
    const t = this._t;
    this._fsButton.textContent = this._fsOpen ? "✕" : "⛶";
    this._fsButton.title = this._fsButton.ariaLabel = this._fsOpen ? t.fullScreenClose : t.fullScreen;
  }

  _moveMap(target, restore) {
    // Keep the same spot in the middle of the view when the map changes size.
    const c = this._canvas, st = this._stage;
    const fx = (c.scrollLeft + c.clientWidth / 2) / (st.offsetWidth || 1);
    const fy = (c.scrollTop + c.clientHeight / 2) / (st.offsetHeight || 1);
    restore();
    requestAnimationFrame(() => {
      c.scrollLeft = fx * st.offsetWidth - c.clientWidth / 2;
      c.scrollTop = fy * st.offsetHeight - c.clientHeight / 2;
    });
  }

  _openFull() {
    if (this._fsOpen || !this._mapColumn || this._canvas.hidden) return;
    const map = this._mapColumn;
    this._mapHome = document.createComment("map");
    this._moveMap(this._fs, () => {
      map.replaceWith(this._mapHome);
      this._fs.append(map);
      this._fs.hidden = false;
      this._fsOpen = true;
    });
    document.addEventListener("keydown", this._onFsKey);
    this._syncFs();
    this._fsButton.focus();
  }

  _closeFull() {
    if (!this._fsOpen) return;
    const map = this._mapColumn;
    document.removeEventListener("keydown", this._onFsKey);
    this._moveMap(null, () => {
      this._mapHome.replaceWith(map);
      this._fs.hidden = true;
      this._fsOpen = false;
    });
    this._syncFs();
    this._fsButton.focus();
  }

  _setZoom(next, cx, cy) {
    const canvas = this._canvas;
    const zoom = Math.max(1, Math.min(4, next));
    if (cx == null) { cx = canvas.clientWidth / 2; cy = canvas.clientHeight / 2; }
    const fx = (canvas.scrollLeft + cx) / this._stage.offsetWidth;
    const fy = (canvas.scrollTop + cy) / this._stage.offsetHeight;
    this._zoom = zoom;
    this._stage.style.width = `${100 * zoom}%`;
    canvas.scrollLeft = fx * this._stage.offsetWidth - cx;
    canvas.scrollTop = fy * this._stage.offsetHeight - cy;
    if (this._zoomLabel) this._zoomLabel.textContent = zoom === 1 ? "1:1" : `${Math.round(zoom * 100)}%`;
  }

  _attachMapInput() {
    const canvas = this._canvas;
    // Ctrl/Cmd + wheel (also trackpad pinch) zooms around the pointer; plain wheel scrolls as usual.
    canvas.addEventListener("wheel", (ev) => {
      if (!ev.ctrlKey && !ev.metaKey) return;
      ev.preventDefault();
      const rect = canvas.getBoundingClientRect();
      this._setZoom(this._zoom * Math.exp(-ev.deltaY * 0.01), ev.clientX - rect.left, ev.clientY - rect.top);
    }, { passive: false });
    // Mouse drag pans the map (touch keeps native scrolling). A small threshold keeps marker clicks working.
    let drag = null;
    canvas.addEventListener("pointerdown", (ev) => {
      if (ev.pointerType !== "mouse" || ev.button !== 0) return;
      drag = { x: ev.clientX, y: ev.clientY, left: canvas.scrollLeft, top: canvas.scrollTop, moved: false, id: ev.pointerId };
    });
    canvas.addEventListener("pointermove", (ev) => {
      if (!drag || ev.pointerId !== drag.id) return;
      const dx = ev.clientX - drag.x, dy = ev.clientY - drag.y;
      if (!drag.moved && Math.hypot(dx, dy) < 5) return;
      if (!drag.moved) { drag.moved = true; canvas.setPointerCapture(ev.pointerId); canvas.classList.add("dragging"); }
      canvas.scrollLeft = drag.left - dx;
      canvas.scrollTop = drag.top - dy;
    });
    const end = () => {
      if (drag?.moved) { this._justDragged = true; setTimeout(() => { this._justDragged = false; }, 0); }
      canvas.classList.remove("dragging");
      drag = null;
    };
    canvas.addEventListener("pointerup", end);
    canvas.addEventListener("pointercancel", end);
    canvas.addEventListener("click", (ev) => { if (this._justDragged) ev.stopPropagation(); }, true);
  }

  _buildModal() {
    const t = this._t;
    this._modal = el("div", null, { class: "modal", hidden: "", role: "dialog", "aria-modal": "true" });
    const box = el("div", null, { class: "modal-box" });
    const head = el("div", null, { class: "modal-head" });
    const close = el("button", t.camClose, { type: "button", class: "close" });
    close.addEventListener("click", () => this._closeCamera());
    this._camHeading = el("h2");
    head.append(this._camHeading, close);
    this._camSelect = el("select", null, { "aria-label": t.camChoose });
    this._camSelect.addEventListener("change", () => this._showCamera());
    this._camImage = el("img", null, { alt: "" });
    this._camLink = el("a", t.camMore, { target: "_blank", rel: "noopener noreferrer" });
    const more = this._camLink;
    box.append(head, this._camSelect, this._camImage, more);
    this._modal.append(box);
    this._modal.addEventListener("click", (ev) => { if (ev.target === this._modal) this._closeCamera(); });
    this._onKey = (ev) => { if (ev.key === "Escape" && !this._modal.hidden) this._closeCamera(); };
  }

  _buildFoodModal() {
    const t = this._t;
    this._foodModal = el("div", null, { class: "modal", hidden: "", role: "dialog", "aria-modal": "true" });
    const box = el("div", null, { class: "modal-box" });
    const head = el("div", null, { class: "modal-head" });
    const close = el("button", t.camClose, { type: "button", class: "close" });
    close.addEventListener("click", () => this._closeFood());
    this._foodHeading = el("h2");
    head.append(this._foodHeading, close);
    this._foodList = el("div", null, { class: "food-list", style: "display:grid;gap:10px" });
    box.append(head, this._foodList);
    this._foodModal.append(box);
    this._foodModal.addEventListener("click", (ev) => { if (ev.target === this._foodModal) this._closeFood(); });
    this._onFoodKey = (ev) => { if (ev.key === "Escape" && !this._foodModal.hidden) this._closeFood(); };
  }

  _openFood(pin) {
    const t = this._t;
    this._foodHeading.textContent = t.foodTitle(pin.name, pin.places.length);
    this._foodModal.setAttribute("aria-label", this._foodHeading.textContent);
    this._foodList.replaceChildren(...pin.places.map((p) => {
      const card = el("article", null, { class: "place" });
      card.append(el("h3", p.name));
      if (p.text) card.append(el("p", p.text));
      if (p.tags?.length) {
        const tags = el("div", null, { class: "tags" });
        tags.append(...p.tags.map((tag) => el("span", t.foodTags?.[tag] || tag)));
        card.append(tags);
      }
      const links = el("div", null, { class: "links" });
      const add = (label, href, ext = true) => links.append(el("a", label, ext ? { href, target: "_blank", rel: "noopener noreferrer" } : { href }));
      if (p.phone) add(`📞 ${t.foodCall}`, `tel:${p.phone.trim()}`, false);
      if (p.lat != null && p.lon != null) add(`📍 ${t.foodMap}`, `https://www.google.com/maps/search/?api=1&query=${p.lat},${p.lon}`);
      if (p.booking && /^https?:/i.test(p.booking)) add(`🍽️ ${t.foodBook}`, p.booking);
      if (p.facebook && /^https?:/i.test(p.facebook)) add("Facebook", p.facebook);
      if (links.children.length) card.append(links);
      return card;
    }));
    this._foodModal.hidden = false;
    document.addEventListener("keydown", this._onFoodKey);
    this._foodModal.querySelector("button.close").focus();
  }

  _closeFood() {
    this._foodModal.hidden = true;
    document.removeEventListener("keydown", this._onFoodKey);
  }

  get _cams() { return this._config?.show_cameras === false ? [] : this._data?.cameras || []; }

  _syncCamModal() {
    const cams = this._cams;
    const resort = this._data?.resort;
    this._camHeading.textContent = this._t.camTitle(resort?.name || "SkiStar");
    this._modal.setAttribute("aria-label", this._camHeading.textContent);
    if (resort?.webcam_page) this._camLink.href = CAM_BASE + resort.webcam_page;
    const signature = cams.map((c) => c.id).join("|");
    if (this._camSig !== signature) {
      const keep = this._camSelect.value;
      this._camSig = signature;
      this._camSelect.replaceChildren(...cams.map((c) => el("option", c.name, { value: c.id })));
      if (cams.some((c) => c.id === keep)) this._camSelect.value = keep;
    }
  }

  _showCamera() {
    this._syncCamModal();
    const cam = this._cams.find((c) => c.id === this._camSelect.value) || this._cams[0];
    if (!cam) return;
    this._camImage.alt = cam.name;
    this._camImage.src = `${CAM_BASE}/LpvImageService/WebcamImage/${cam.image}/1024`;
  }

  _openCamera(id) {
    this._syncCamModal();
    if (id) this._camSelect.value = id;
    this._showCamera();
    this._modal.hidden = false;
    document.addEventListener("keydown", this._onKey);
    clearInterval(this._camTimer);
    this._camTimer = setInterval(() => this._showCamera(), 60000);
    this._modal.querySelector("button.close").focus();
  }

  _closeCamera() {
    this._modal.hidden = true;
    this._camImage.removeAttribute("src");
    clearInterval(this._camTimer);
    document.removeEventListener("keydown", this._onKey);
  }

  _render() {
    if (!this._body) return;
    const t = this._t;
    const cfg = this._config;
    this._title.textContent = cfg.title || (this._data?.resort ? `${t.title} ${this._data.resort.name}` : t.title);
    // Banner: only real problems. SkiStar's "Right now" notice (unless it just says things are fine) plus every
    // lift/slope SkiStar lists as "Closed due to ..."; nothing to report = no banner.
    const noticeAreas = this._data?.areas || {};
    const noticeSlugs = (cfg.areas?.length ? cfg.areas : Object.keys(noticeAreas)).filter((k) => noticeAreas[k]);
    const issues = [];
    const itemLine = (item, when = "") => {
      // One format for every lift/slope on the banner: [number] Name: reason (the notice's own time goes underneath).
      const name = item.name && item.name !== item.number ? `${item.name}: ` : "";
      return line(item, `${name}${this._note(item.status)}`, true, when);
    };
    const reported = new Set(); // lifts/slopes already on the banner, so the notice and the item's own status never list one twice
    const line = (item, text, badge = true, when = "") => {
      // A lift/slope that is on the map/lists: pressing its line highlights it like pressing its marker or list row.
      const b = el("button", null, { type: "button", class: "notice-item" });
      if (badge && item?.number) b.append(el("b", item.number));
      const body = el("span", text, { class: "notice-text" });
      if (when) body.append(el("span", `· ${when}`, { class: "notice-time" }));
      b.append(body);
      b.addEventListener("click", () => this._focusIssue(item.id));
      return b;
    };
    const everyItem = noticeSlugs.flatMap((slug) => (noticeAreas[slug].items || []).map((i) => ({ ...i, areaSlug: slug })));
    const notice = this._data?.notice;
    if (notice?.issue) {
      const text = notice.text.toLowerCase();
      const hit = everyItem.find((i) => i.name && i.name.length > 3 && text.includes(i.name.toLowerCase()));
      // SkiStar publishes the notice text in English only; the label and time are translated. The time belongs to this
      // message only (the lift/slope status lines below carry no time of their own).
      const when = notice.published ? `${t.published}: ${notice.published}` : "";
      const stamp = (notice.published || "").replace(/^today\s+/i, ""); // "Today 09:05" -> "09:05", shown inline after the reason
      if (hit) {
        reported.add(hit.id);
        // The same lift is usually also "Closed due to ..." in the list: show it in the standard format, with the notice's time.
        issues.push(/^Closed due to/i.test(hit.status || "") ? itemLine(hit, stamp) : line(hit, notice.text, false, stamp));
      }
      else {
        const msg = el("span", notice.text);
        if (when) msg.append(el("small", when));
        issues.push(msg);
      }
    }
    for (const item of everyItem) {
      if (!/^Closed due to/i.test(item.status || "") || reported.has(item.id)) continue;
      reported.add(item.id);
      issues.push(itemLine(item));
    }
    const extra = this._data?.extra_hours;
    this._extra.hidden = !extra;
    if (extra) this._extra.textContent = t.extraNote(extra.kind, extra.end);
    this._noticeCount = issues.length;
    this._notice.hidden = !issues.length || this._noticeOn === false;
    this._syncFs();
    if (issues.length) {
      const list = el("div", null, { class: "notice-list" });
      list.append(...issues);
      this._notice.replaceChildren(el("strong", t.noticeTitle), list);
    }
    const areas = this._data?.areas || {};
    const allowed = cfg.areas?.length ? cfg.areas : Object.keys(areas);
    const slugs = allowed.filter((s) => areas[s]);
    const signature = slugs.join("|");
    if (this._sig !== signature) {
      this._sig = signature;
      this._select.replaceChildren(new Option(t.allAreas, ""));
      for (const s of slugs) this._select.add(new Option(areas[s].name, s));
    }
    if (!slugs.includes(this._area)) this._area = "";
    this._select.value = this._area;
    // Kept in place (dimmed) for a resort with a single area, so the row does not move between resorts.
    this._select.disabled = slugs.length < 2;

    const usable = !this._error && slugs.length > 0;
    this._message.hidden = usable;
    this._message.textContent = t.stale;
    this._columns.hidden = !usable;
    const shown = usable ? (this._area ? [this._area] : slugs) : [];

    this._items = new Map();
    for (const s of shown) for (const item of areas[s].items || []) this._items.set(item.id, { ...item, areaName: areas[s].name, areaSlug: s });
    if (this._forced && this._selected !== this._forced) this._forced = "";
    // Closed items stay hidden unless "Show closed" is on; the one pressed in the issues banner is shown on its own.
    const visible = [...this._items.values()].filter((i) => i.id === this._forced || (this._kinds[i.kind] !== false && (this._closed || i.open)));
    // Some resorts (e.g. Åre, Sälen) have a separate piste map per area: show one map at a time.
    const maps = [];
    for (const s of shown) {
      const m = areas[s]?.map;
      if (!m) continue;
      let entry = maps.find((x) => x.url === m.url);
      if (!entry) { entry = { ...m, names: [] }; maps.push(entry); }
      entry.names.push(areas[s].name);
    }
    if (!maps.some((m) => m.url === this._mapChoice)) this._mapChoice = maps[0]?.url || "";
    const map = maps.find((m) => m.url === this._mapChoice) || null;
    const mapSig = maps.map((m) => `${m.url}:${m.names.join(",")}`).join("|");
    if (this._mapSig !== mapSig) {
      this._mapSig = mapSig;
      this._mapSelect.replaceChildren(...maps.map((m) => el("option", m.names.join(" · "), { value: m.url })));
    }
    this._mapSelect.value = this._mapChoice;
    this._mapSelect.hidden = maps.length < 2;
    this._map = map;
    this._canvas.hidden = !map;
    this._fsButton.hidden = !map;
    if (!map && this._fsOpen) this._closeFull();
    if (map && this._lastMapUrl !== map.url) {
      this._lastMapUrl = map.url;
      this._stage.style.aspectRatio = `${map.width} / ${map.height}`;
      this._image.src = map.url;
    }

    this._markerLayer.replaceChildren();
    this._markers = new Map();
    const groups = new Map();
    if (map) {
      for (const item of visible) {
        if (!item.point || areas[item.areaSlug]?.map?.url !== map.url) continue;
        const key = item.point.join(",");
        if (!groups.has(key)) groups.set(key, []);
        groups.get(key).push(item);
      }
    }
    for (const group of groups.values()) {
      const [x, y] = group[0].point;
      const pin = el("button", group.length > 1 ? String(group.length) : group[0].number || "•", {
        class: `pin ${group[0].kind} ${group[0].grade}`.trim(), type: "button", "aria-label": group.map(heading).join(", "),
      });
      pin.style.left = `${(100 * x) / map.width}%`;
      pin.style.top = `${(100 * y) / map.height}%`;
      pin.classList.toggle("closed", group.every((i) => this._phase(i) === "closed"));
      pin.classList.toggle("off", group.every((i) => !this._on(i)));
      pin.addEventListener("click", () => this._pickGroup(group));
      for (const item of group) this._markers.set(item.id, pin);
      this._markerLayer.append(pin);
    }

    const allCams = this._cams;
    this._camButton.hidden = !allCams.length;
    const camPins = allCams.filter((c) => map && c.point && c.map === map.url);
    this._hasCams = camPins.length > 0;
    for (const cam of this._camsOn === false ? [] : camPins) {
      const b = el("button", null, { type: "button", class: "cam", "aria-label": t.camMarker(cam.name), title: cam.name });
      b.textContent = "📷";
      b.style.left = `${(100 * cam.point[0]) / map.width}%`;
      b.style.top = `${(100 * cam.point[1]) / map.height}%`;
      b.addEventListener("click", () => this._openCamera(cam.id));
      this._markerLayer.append(b);
    }

    const foodPins = (this._data?.food_pins || []).filter((f) => map && f.map === map.url);
    this._hasFood = foodPins.length > 0;
    this._syncFs();
    if (this._foodOn) {
      for (const pin of foodPins) {
        const b = el("button", null, { type: "button", class: "food", "aria-label": t.foodMarker(pin.name, pin.places.length), title: pin.name });
        b.append(document.createTextNode("🍴"), el("b", String(pin.places.length)));
        b.style.left = `${(100 * pin.point[0]) / map.width}%`;
        b.style.top = `${(100 * pin.point[1]) / map.height}%`;
        b.addEventListener("click", () => this._openFood(pin));
        this._markerLayer.append(b);
      }
    }

    this._rows = new Map();
    for (const kind of ["lift", "slope"]) this._renderList(kind, visible.filter((i) => i.kind === kind));
    this._lists.lift.hidden = !cfg.show_lists || this._kinds.lift === false;
    this._lists.slope.hidden = !cfg.show_lists || this._kinds.slope === false;
    const listCount = (this._lists.lift.hidden ? 0 : 1) + (this._lists.slope.hidden ? 0 : 1);
    this._columns.classList.toggle("lists-1", listCount === 1);
    this._columns.classList.toggle("lists-0", listCount === 0);
    this._renderWeather(shown.length ? [areas[shown[0]].name, areas[shown[0]]] : null);
    const missing = usable && shown.some((s) => !areas[s]?.items);
    if (missing) { this._message.hidden = false; this._message.textContent = t.missing; }
    if (!visible.some((i) => i.id === this._selected)) this._selected = "";
    this._updateSelection();
  }

  // Phase from the backend: running | open (hours unknown) | opens_later | closed_for_day | closed. `window` marks items outside regular hours during a morning/evening window.
  _phase(item) { return item.phase || (item.open ? "running" : "closed"); }
  _on(item) { const p = this._phase(item); return p === "running" || p === "open"; }

  _statusText(item) {
    const t = this._t;
    const phase = this._phase(item);
    const end = item.hours?.[1];
    const raw = item.status || "";
    // Keep SkiStar's own reason for partial or special closures (e.g. "Closed due to competition").
    const note = /partial|lower part|due to/i.test(raw) ? ` · ${this._note(raw.replace(/^(Open|Closed)\b\s*(\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2})?/, "").trim() || raw)}` : "";
    switch (phase) {
      case "running": return (end ? t.until(end) : t.open) + (/partial|lower part/i.test(raw) ? note : "");
      case "open": return t.open + (/partial|lower part/i.test(raw) ? note : "");
      case "opens_later": return t.opensAt(item.hours[0]);
      case "closed_for_day": return item.window ? t.outsideHours(item.window) : t.closedDay;
      default: return /due to/i.test(raw) ? this._note(raw) : t.closed;
    }
  }

  _renderList(kind, items) {
    const t = this._t;
    const label = kind === "lift" ? t.lifts : t.slopes;
    const all = [...this._items.values()].filter((i) => i.kind === kind);
    const running = all.filter((i) => this._on(i)).length;
    const today = all.filter((i) => i.open).length;
    const head = el("h2", label);
    head.append(el("small", t.openCount(running) + (today !== running ? ` · ${t.todayCount(today)}` : "")));
    const list = el("ul");
    // Running first, then open (hours unknown) and open outside regular hours, opens later, closed for the day, closed; SkiStar's order within each group.
    const rank = { running: 0, open: 1, opens_later: 2, closed_for_day: 3 };
    items = items.map((item, index) => ({ item, index, rank: item.window && this._phase(item) === "closed_for_day" ? 1 : rank[this._phase(item)] ?? 4 }))
      .sort((a, b) => a.rank - b.rank || a.index - b.index).map((x) => x.item);
    for (const item of items) {
      const on = this._on(item);
      const row = el("button", null, { type: "button", class: on ? "row" : "row off", "aria-pressed": "false" });
      const badge = el("span", item.number || "–", { class: `badge ${item.kind} ${item.grade}`.trim() });
      const body = el("span", null, { class: "row-body" });
      const phase = this._phase(item);
      body.append(el("strong", item.name), el("small", this._statusText(item), { class: on ? "open" : phase === "opens_later" || phase === "closed_for_day" ? "later" : "" }));
      row.append(badge, body);
      row.addEventListener("click", () => {
        if (this._selected === item.id) { this._clearSelection(); return; }
        this._selectItem(item, true);
      });
      const li = el("li");
      li.append(row);
      list.append(li);
      this._rows.set(item.id, row);
    }
    this._lists[kind].replaceChildren(head, items.length ? list : el("p", t.none(label), { class: "empty" }));
  }

  // From the issues banner: reveal just that lift/slope (also if closed or in another area) and highlight it everywhere.
  _focusIssue(id) {
    // Pressing the same banner line again hides it (and un-highlights it) so Show closed isn't needed to get rid of it.
    if (this._forced === id && this._selected === id) { this._forced = ""; this._selected = ""; this._render(); return; }
    let item = this._items.get(id);
    if (!item || (!this._closed && !item.open && this._forced !== id)) {
      this._forced = id;
      this._selected = id;
      if (!item) { this._area = ""; this._select.value = ""; }
      this._render();
      item = this._items.get(id);
    }
    if (!item) return;
    this._selectItem(item, true);
    const row = this._rows.get(id);
    const list = row?.closest("ul");
    if (row && list) list.scrollTop = row.offsetTop - list.offsetTop - list.clientHeight / 2;
  }

  // Show lifts / Show slopes: hiding a kind also drops its highlight.
  _setKind(kind, on) {
    this._kinds[kind] = on;
    if (!on && this._items.get(this._selected)?.kind === kind) { this._forced = ""; this._selected = ""; }
  }

  // Pressing the highlighted lift/slope again removes the highlight (a revealed closed item goes away again).
  _clearSelection() {
    const wasForced = !!this._forced;
    this._forced = "";
    this._selected = "";
    if (wasForced) this._render(); else this._updateSelection();
  }

  _pickGroup(group) {
    const index = group.findIndex((i) => i.id === this._selected);
    // Markers sharing one spot cycle through their items; after the last one the next press clears the highlight.
    if (index === group.length - 1) { this._clearSelection(); return; }
    const item = group[(index + 1) % group.length];
    this._selectItem(item, false);
    const row = this._rows.get(item.id);
    const list = row?.closest("ul");
    if (row && list) list.scrollTop = row.offsetTop - list.offsetTop - list.clientHeight / 2;
  }

  _selectItem(item, center) {
    if (this._kinds[item.kind] === false) { this._kinds[item.kind] = true; this._render(); }
    if (this._forced && item.id !== this._forced) { this._forced = ""; this._selected = item.id; this._render(); }
    const itemMap = this._data?.areas?.[item.areaSlug]?.map?.url;
    if (itemMap && this._map && itemMap !== this._map.url) {
      this._mapChoice = itemMap;
      this._selected = item.id;
      this._render();
      return;
    }
    this._selected = item.id;
    this._updateSelection();
    if (center && this._markers.has(item.id) && this._map) {
      const [x, y] = item.point;
      this._canvas.scrollTo({
        top: (y / this._map.height) * this._stage.offsetHeight - this._canvas.clientHeight / 2,
        left: (x / this._map.width) * this._stage.offsetWidth - this._canvas.clientWidth / 2,
      });
    }
  }

  _updateSelection() {
    const t = this._t;
    for (const [id, row] of this._rows) row.setAttribute("aria-pressed", String(id === this._selected));
    for (const pin of new Set(this._markers.values())) pin.classList.remove("selected");
    this._markers.get(this._selected)?.classList.add("selected");
    const current = this._items.get(this._selected);
    if (!current) { this._detail.textContent = t.pick; return; }
    const status = this._statusText(current);
    let queue = current.queue;
    if (queue === "No queue") queue = t.noQueue;
    const parts = [current.areaName, status, queue];
    if (!this._markers.has(current.id)) parts.push(t.noPosition);
    this._detail.replaceChildren(el("strong", heading(current)), el("span", parts.filter(Boolean).join(" · ")));
  }

  _renderWeather(entry) {
    const t = this._t;
    const [areaName, area] = entry || [];
    const w = area?.weather;
    if (!w || !this._config.show_weather) { this._weather.textContent = ""; return; }
    const top = w.top;
    let topText = "";
    if (top?.temperature != null) {
      topText = `${t.top} ${top.temperature} °C`;
      if (top.wind != null) topText += `, ${t.wind} ${top.wind} m/s`;
      if (top.gust != null) topText += ` (${t.gusts} ${top.gust} m/s)`;
    }
    const parts = [
      this._note(w.condition),
      topText,
      w.valley?.temperature != null && `${t.valley} ${w.valley.temperature} °C`,
      w.snow?.terrain != null && `${t.terrain} ${w.snow.terrain} cm`,
      w.snow?.slope != null && `${t.slope} ${w.snow.slope} cm`,
      w.snow?.["24 hour snowfall"] != null && `${t.fresh} ${w.snow["24 hour snowfall"]} cm`,
    ];
    if (area.hours_today) parts.push(`${t.hours} ${area.hours_today[0]}–${area.hours_today[1]}`);
    this._weather.textContent = (this._area ? "" : `${areaName} · `) + parts.filter(Boolean).join(" · ");
  }
}

class SkiStarMapCardEditor extends HTMLElement {
  // Show the real default (hidden) in the form when the card YAML does not set it.
  setConfig(config) { this._config = { notices_start_hidden: true, ...config }; this._draw(); }
  set hass(hass) { this._hass = hass; if (this._form) this._form.hass = hass; }
  _draw() {
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) => s.label || s.name;
      this._form.addEventListener("value-changed", (ev) =>
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: ev.detail.value }, bubbles: true, composed: true })));
      this.append(this._form);
    }
    this._form.hass = this._hass;
    this._form.schema = [
      { name: "title", label: "Title", selector: { text: {} } },
      { name: "resorts", label: "Resorts to show (leave empty for all set up; viewers can also choose with the ⚙ button)", selector: { select: { multiple: true, options: [["trysil", "Trysil"], ["hemsedal", "Hemsedal"], ["are", "Åre"], ["salen", "Sälen"], ["vemdalen", "Vemdalen"]].map(([value, label]) => ({ value, label })) } } },
      { name: "default_resort", label: "Default resort (optional; otherwise the one set in the integration)", selector: { select: { options: [["trysil", "Trysil"], ["hemsedal", "Hemsedal"], ["are", "Åre"], ["salen", "Sälen"], ["vemdalen", "Vemdalen"]].map(([value, label]) => ({ value, label })) } } },
      { name: "language", label: "Default language", selector: { select: { options: [{ value: "en", label: "English" }, { value: "nb", label: "Norsk" }, { value: "sv", label: "Svenska" }, { value: "auto", label: "Follow Home Assistant user" }] } } },
      { name: "show_language_switch", label: "Show EN | NO | SE switch", selector: { boolean: {} } },
      { name: "show_cameras", label: "Show webcams", selector: { boolean: {} } },
      { name: "show_legend", label: "Show map key (colour legend)", selector: { boolean: {} } },
      { name: "show_weather", label: "Show weather and snow", selector: { boolean: {} } },
      { name: "show_lists", label: "Show lift and slope lists", selector: { boolean: {} } },
      { name: "show_closed", label: "Show closed lifts and slopes", selector: { boolean: {} } },
      { name: "notices_start_hidden", label: "Start with the operational notifications hidden (on by default; viewers can show them with the Notices button)", selector: { boolean: {} } },
    ];
    this._form.data = this._config;
  }
}

customElements.define("skistar-resort-card", SkiStarMapCard);
customElements.define("skistar-resort-card-editor", SkiStarMapCardEditor);
window.customCards = window.customCards || [];
window.customCards.push({ type: "skistar-resort-card", name: "SkiStar resort map", description: "Interactive lift and slope map from SkiStar", preview: false });
