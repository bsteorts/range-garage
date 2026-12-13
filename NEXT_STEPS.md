# Next steps

## 1. Real charging stations (needs developer.nlr.gov allowed)
NREL's API moved to developer.nlr.gov on May 29, 2026 (same API, new domain).
Run `python3 data-tools/fetch_chargers.py` to write `app/chargers.json`: every public DC fast charger
in the US and Canada with network, plug types (CCS / NACS / CHAdeMO), max kW, number of fast ports,
and max vehicle class (medium/heavy duty = larger vehicles and trailers likely fit).

**Status (Dec 10, 2026): done.** `app/chargers.json` (branch `charger-data`) holds 19,045 public DC fast
stations in the US and Canada, built from the two AFDC Data Download CSVs (stations + EV charging units).
Max kW comes from the units file per plug type (CCS / NACS / CHAdeMO); 52 stations had no power listed and
use the network's typical figure (labeled "estimate"). developer.nlr.gov was blocked in that session, so
the API path wasn't used; it produces the same file. Refresh monthly with the same two downloads.

Done in the app:
- Charger icons with the fast-charger count, network color, faded when the plug doesn't fit; dots when zoomed out.
- Tap for network, plug types, max kW (marked "estimate" when the record has none), charger count,
  pull-through icon (yes / no / unknown) and medium/heavy-duty vehicle class.
- Planner uses only real stations within 1.5 mi of the route that fit one of the car's plugs: per-car
  "Charge port" (guessed from make until set) plus "Adapters you carry" (branch `connector-options`).
- Charge time uses min(station kW, car's curve); clear warning when a leg has no fitting station.

Still open:
- Live availability ("4/6") is not in the DOE data. A live feed is needed (per-network OCPI feeds,
  which NEVI-funded stations must publish, or a commercial API).
- Pull-through: neither DOE download has a pull-through field, so all stations show "unknown". Needs another
  source (NEVI-funded stations must publish it in their network's API).
- Tesla Superchargers open to other brands aren't separated from Tesla-only sites in the DOE data, so a
  CCS car with a NACS adapter may be sent to a Supercharger that only serves Teslas. Needs a source that
  flags non-Tesla access.

## 2. RV + towing data
**Bridge clearances: done (branch `bridge-clearances`).** `app/bridges.json` from the National Bridge Inventory
(49,808 clearances under 16 ft 6 in; 20,948 tied to a numbered highway). Checks run: LA → Monterey with 11, 13,
14 and 15 ft trailers (none under 14 ft 6 in on US-101 in that corridor; 15 ft lists 82 bridges and keeps the
direct route because the detour would be absurd), SF → Santa Rosa (a doubtful 13 ft figure on US-101 warns only),
St. Joseph MO (US-169 shares I-29: flagged "check signs").
Known limits: the road under a bridge comes from free text; concurrent routes (US-169 on I-29) only get a
"check signs" note because the highway map names one route per road; NBI figures have errors (marked doubtful
where obvious). RV dump, water fill and diesel still need OpenStreetMap:

### RV dump stations and water fills
**App side done (branch `rv-stops`):** the Trip panel offers "RV dump station" / "Fresh water fill" when a camper is
selected and suggests one before each overnight stop and the destination. **Data still needed:** both OSM sources
were unreachable from the build session, and Mapbox search has too few (1 dump station, 0 water fills in a 60 × 50 mi
test area on US-101). Easiest: run this at overpass-turbo.eu in a browser, Export → raw OSM data (or GeoJSON), then
`python3 data-tools/fetch_osm.py --file export.json`:

```
[out:json][timeout:300];
area["ISO3166-1"="US"][admin_level=2]->.us;
(
  nwr["amenity"="sanitary_dump_station"](area.us);
  nwr["amenity"="water_point"](area.us);
  nwr["amenity"="fuel"]["fuel:diesel"="yes"]["hgv"~"yes|designated"](area.us);
);
out center tags;
```

### OpenStreetMap part (needs an Overpass server or download.geofabrik.de)
overpass-api.de bans shared cloud servers. `overpass.kumi.systems` is allowed but its database was down
on Dec 9, 2026. Run `python3 data-tools/fetch_osm.py` when it is up to write `app/poi.json`:
RV dump stations, water fill points, diesel stations (truck stops flagged), and low clearances under 15 ft.
Fallback: Geofabrik state extracts + `osmium tags-filter` for the same tags.

**Status (Dec 9, 2026): app side done on branch `rv-towing-layers`; data not fetched yet.**
overpass.kumi.systems answers but its database is down ("No such file ... osm3s_osm_base").
download.geofabrik.de connections are dropped by the session's network proxy. Next session: run
`fetch_osm.py`, or if Overpass is still down, `pip install osmium && python3 data-tools/fetch_osm_geofabrik.py`
(tested offline on a small sample file only). Commit `app/poi.json` (check its size first; split by
region if it's too big) and publish it with the app.

Done in the app (turns on automatically when `app/poi.json` exists):
- Dump, water and diesel icons on the map (zoomed in), nearest of each within 15 mi next to each stop.
- Low clearances as yellow height signs (red when below the trailer + 6 in); tap for details.
- Router skips highway-map edges within 0.35 mi of a too-low clearance tagged with the same route
  number (e.g. ref "US 101"); falls back with a warning if there is no way around. Clearances with
  no route number on unnamed stretches show as "check signs". Warnings in the trip summary,
  directions and drive mode.

Still open:
- The highway map is Natural Earth (coarse). Clearances on local streets and exits aren't routed around,
  only flagged when they look on-route. The street-level phone app should use OSM routing with
  maxheight as a hard limit.
- Trailer heights default to typical values per type; users should set theirs.

## 3. Address search
**Done on branch `address-search`:** any US address through the viewer's Mapbox connector, plus coordinates.
Still open:
- TomTom Maps connector as a second source (wanted, but not connected in the session that built this).
- Viewers without Mapbox (or where the Claude app doesn't pass connectors to artifacts, possibly the phone app) get
  city names, coordinates, map links and pick-on-map, but not street-address lookup: an artifact can't call outside
  services itself. Only a native app (or a page hosted outside Claude) can call a geocoder directly every time.
- Routing covers only the US, Canada and Mexico highway map; addresses are snapped to the nearest highway node,
  so the last few miles to a street address are estimated (straight line × 1.25).

## 4. Map
**Done on branch `map-ux`:** deep zoom, charger groups, list for sites at one spot, layers panel with filters,
"Add as a stop" from a charger card, popups with a close button that stay above the phone bottom sheet.
Still open:
- The base map is Natural Earth highways only, so zoomed all the way in there are no streets under the
  chargers. A street-level base map (Mapbox tiles through the connector, or the phone app) would fix that.
- Network filter (e.g. only Electrify America + Tesla) in the layers panel.

## 5. ABRP / Waze parity (branch `abrp-waze-parity`)
Done: battery slider with range (trip + Garage), route options with labels, network filter, spoken directions.
Biggest remaining gaps, in order: live traffic and real ETAs; a street-level base map and turn-by-turn on real
streets (needs a routing engine, e.g. Mapbox Directions through the connector); live charger availability; live car
data (state of charge from the car); charger amenities, photos, opening hours and reliability; CarPlay / Android Auto
(needs a native app); speed cameras and hazard data beyond our own driver reports. Full report: see the chat on Dec 9, 2026.

## 6. Live GPS (branch `live-gps-nav`)
Tested with a simulated moving device location in Chrome over https (LA → US-101 north, off route at Pomona, reroute).
Fixed: round-trip legs on the same road confused progress; off-route fixes reset progress; no reroute. Also fixed a
Natural Earth label (I-210 Sylmar–Pomona was named I-215). Limit: Claude artifacts refuse device location, so real GPS
only works when the page runs outside Claude (hosted page or the native app).

## 7. Nav app (branch `nav-app`)
Hosted mode: Mapbox street tiles, Search Box geocoding, Directions with maneuvers and traffic, wake lock, recenter,
speed-based zoom, installable (manifest, icons, service worker), GitHub Pages workflow. Tested in Chrome with stand-in
Mapbox replies and a moving GPS position; not yet tested against the live Mapbox APIs (the build session can't reach them).
To do: enable Pages; restrict the Mapbox token; check the first real drive (maneuver timing, voice); lane guidance and
speed limits from Mapbox annotations; reroute through Mapbox instead of the highway map; charger stops as Directions
waypoints so the street route goes through each charger.

## 8. Other ideas
- Live charger availability: needs a live feed (OCPI feeds from networks, or a commercial API).
- Phone app with live GPS navigation and a street-level map.
- Gas, hybrid and diesel vehicles (planned for March).
