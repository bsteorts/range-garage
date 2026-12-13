# Range Garage

A map-first EV road-trip planner for households with more than one EV, and for towing.

- Full-screen highway map of the US, Canada and Mexico with fastest-time routing (Dijkstra over the highway network, weighted by road class speed), highway shields, and 26,700 searchable cities and towns
- Fastest charging plan: a dynamic program over candidate stops every ~12 mi and battery level in 0.5% steps minimizes charge time + 5 min per stop, never arriving below the reserve
- Numbered stops in travel order, a color per leg with direction arrows, legs offset to the right so out-and-back trips read clearly; each charge stop shows arrival %, charge-to %, minutes, and the next stop it gets you to
- "I can charge here" switches for home, hotels and rentals, so the plan skips fast chargers you don't need
- Charging stops planned from battery size, efficiency, charging curve, weather, speed and trailer
- Car picker by year, make, model and trim: every EPA-rated EV for 2024 to 2027 (1,166 versions), with manufacturer battery sizes where published, marketing trim names for popular models, peak DC kW and official 10–80% times where known
- Leave now or pick a day and time up to a week ahead; itinerary shows the day and time of every charge stop
- Address search for every stop: suggestions as you type for any US street address, business or place, through the viewer's Mapbox connector (Claude artifacts can't call outside sites directly, so the page asks Mapbox through Claude). Without the connector, city and town names in the US, Canada and Mexico still autocomplete, and you can paste coordinates such as `36.6, -121.9`. Stops outside the highway map get a clear "can't route there yet" message
- Bottom sheet you can drag (peek, half, full) on phones; hideable side panel on desktop
- Trailers: 14 types with weight and length; towing energy model
- Free tier (1 car, 1 trailer) and Plus preview (more cars and trailers, car comparison)
- Start trip: follows device GPS where available (simulated drive otherwise) with a guide-sign banner, next-charge prompt, live battery estimate and a typical speed limit sign
- Waze-style driver reports (traffic, police, crash, construction, stopped vehicle, hazard, road closed), shared between users and shown as alerts ahead while driving
- Links near each stop for gas, diesel, RV dump stations and fresh water
- RV stops on the trip: when you pick a camper (travel trailer, fifth wheel, toy hauler, truck camper, pop-up or teardrop), the Trip panel offers "RV dump station" and "Fresh water fill". Turn either on and the itinerary suggests one near the end of each driving day (on the route within 3 mi in the last 90 mi before each overnight stop and the destination, else the nearest within 15 mi of the stop), shows it on the map and in Directions, with "Add as a stop". Needs `app/poi.json`
- RV and towing layer (when `app/poi.json` is present): RV dump stations, RV water fill points and diesel stations (truck stops flagged) as icons on the map and listed with their distance next to each stop; low clearances drawn as height signs only when the trip has a trailer: red for ones lower than the trailer + 6 in, and every clearance when zoomed in to street level
- Low bridges (National Bridge Inventory, plus OpenStreetMap when `poi.json` is present): with a trailer selected, the router avoids highway stretches with a posted clearance lower than the trailer's height + 6 in, says how many it routed around, and warns (in the trip summary, directions and while driving) about any it can't avoid. Without `poi.json` it says bridge heights aren't checked
- Real DC fast chargers (when `app/chargers.json` is present): every public DC fast station on the map, with an icon showing its number of fast chargers, colored by network and faded if it doesn't fit your plug. Tap one for its network, plug types (CCS / NACS / CHAdeMO), max kW, number of chargers and a pull-through icon (yes / no / unknown)
- Battery slider (ABRP-style) on the trip and on every car in Garage: drag the charge you have now and see the range it gives at your highway pace, weather and trailer; each car keeps its own level and the trip starts from the selected car's
- Route options: up to three routes (fastest plus distinct alternatives found by penalizing the roads already used), each with time, miles, charge stops and cost, tagged Fastest / Saves energy / Fewer stops; the others are drawn in grey on the map
- Charging-network filter in the layers panel (top 12 networks): the map and the trip plan use only the networks you pick
- Live GPS navigation in drive mode where the browser allows location: progress follows the stretch you're driving (a road used both ways on a round trip isn't confused with the return), "Off route" shows the distance, and after three fixes more than 1 mi off the route the trip reroutes from your position, keeping the stops you haven't reached and the battery you have left. Inside Claude, artifacts can't read device location, so drive mode there is a simulation (the app says so)
- Spoken directions in drive mode (browser speech, "Voice" button): road changes at 2 mi and on arrival, charge stops within 5 mi, low bridges and driver reports within 2 mi, low battery
- Charger map you can work with: zoom in to street level (about 2 m per pixel); nearby sites group into dark circles with a count (green ring = how many fit your car) so icons never stack; tap a group to zoom in, or to get a list when several sites share one spot (766 such spots in the data); each site's card has "Add as a stop" and "Zoom in"; a layers button filters the map to chargers that fit your car or by minimum power (50 / 150 / 250+ kW)
- The trip planner stops only at real stations within 1.5 mi of the route that fit one of the car's plugs: each car in Garage has its charge port (CCS, NACS or CHAdeMO) and the adapters you carry, so a CCS car with a NACS adapter also uses Tesla Superchargers, and a NACS car with a CCS adapter also uses CCS stations. Charge time uses the station's kW, and each stop adds a small detour estimate. Without `chargers.json`, stops are estimated spots and the app says so


## Two ways to run it

| | Inside Claude (the artifact) | Hosted on its own site (GitHub Pages) |
|---|---|---|
| Live GPS navigation | No: artifacts can't read device location, so drive mode simulates | Yes, with automatic rerouting |
| Address and business search | Through the viewer's Mapbox connector, when Claude passes it to the page | Every time, straight to Mapbox (Search Box API) |
| Map | Built-in highway map | Mapbox street map (navigation day/night styles), zoom follows your speed |
| Directions | Highway level ("US-101 N, 312 mi") | Turn by turn on real streets ("Turn right onto West 3rd Street, 0.5 mi"), traffic-aware times (Mapbox Directions `driving-traffic`), trailer height passed as `max_height` |
| Screen stays on while driving | No | Yes (Wake Lock) |
| Install on the home screen, opens offline with your last data | No | Yes (manifest + service worker) |

The hosted mode turns on automatically when the page isn't inside Claude and `app/config.js` has a Mapbox public token.
`config.js` is not in the repo (GitHub's secret scanning blocks tokens); the workflow writes it from the repository secret `MAPBOX_TOKEN`.
Setup: repo Settings → Secrets and variables → Actions → add `MAPBOX_TOKEN`; Settings → Pages → Source "GitHub Actions";
`.github/workflows/pages.yml` publishes `app/` on every push to `main`. For local testing copy `app/config.example.js` to `app/config.js`.
Then on the phone open the site and use Share → Add to Home Screen. Use a token restricted to the site's URL
(account.mapbox.com/access-tokens → URL restrictions), not the account default, which works from any site.

## Run it

It's a static site. Serve the `app` folder and open `index.html`:

```
cd app
python3 -m http.server 8000
```

Then open http://localhost:8000. Opening the file directly won't work, because the page loads its data files with `fetch`.

## Files

| Path | What it is |
| --- | --- |
| `app/index.html` | The whole app: UI, map renderer (canvas), router, trip planner, drive preview |
| `app/net.json` | US highway graph: nodes, road sequences with names, connector links, ~680 places |
| `app/base.json` | US land outline, state borders and state label points |
| `app/chargers.json` | 19,045 public DC fast charging stations in the US and Canada (DOE data, Dec 10, 2026) from `fetch_chargers.py`, with max kW per plug type |
| `app/bridges.json` | 49,808 bridge clearances under 16 ft 6 in from the National Bridge Inventory (FHWA, via BTS NTAD, Dec 2026), built by `build_bridges.py` |
| `app/poi.json` | RV dump, water, diesel and low clearances from `fetch_osm.py` (not in the repo yet: the Overpass server is down) |
| `app/cars.json` | EV catalog from EPA: `[make, model, year, trim, drive, EPA range mi, usable kWh, mi/kWh at 65 mph*, peak kW, published battery kWh or null, estimated flag, trim name, official 10–80% minutes or 0]` |
| `data-tools/fetch_chargers.py` | Builds `chargers.json` from the DOE station API (developer.nlr.gov) |
| `data-tools/build_bridges.py` | Builds `bridges.json` from the NTAD National Bridge Inventory CSV |
| `data-tools/fetch_osm.py` | Builds `poi.json` from OpenStreetMap via an Overpass server |
| `data-tools/fetch_osm_geofabrik.py` | Same output from Geofabrik extracts when no Overpass server works (needs `pip install osmium`) |
| `data-tools/build_graph.py` | Builds `net.json` from Natural Earth roads and populated places |
| `data-tools/build_cars.py` | Builds `cars.json` from the EPA `vehicles.csv` |
| `data-tools/build_base.js` | Builds `base.json` from us-atlas |

\* Highway efficiency is set so a full battery gives about 92% of EPA range at 65 mph. Where no battery size is published, usable kWh = EPA range × combined kWh/100 mi × 0.89. Charging uses a typical curve capped at the car's peak kW, scaled to the official 10–80% time when one is published.

## Address search (Mapbox connector)

The artifact declares the `mcp` capability for the Mapbox connector's `search_and_geocode_tool` (US only, `country: ['US']`, biased to the map's center, auto-complete on, results cached 10 minutes). Each viewer needs Mapbox connected in claude.ai and approves its use the first time. Searches by street address or by the name of a business, resort or place ("Pismo Coast Village RV Resort"). The page waits for the connector link to come up (it can take a few seconds on phones) and retries the search typed meanwhile; Enter on a street address waits for the first address result. If search fails, the list shows the connector's error code. Ways that always work, with or without the connector: city and town names (offline), coordinates, a pasted Google Maps / Apple Maps / geo: link (the coordinates are read from the link), and "Pick this place on the map" in the list, which places the stop where you tap and keeps the name you typed. Anyone else gets the offline city list. The connector answers in text; `parseMB` reads the name, address and coordinates from it (and also accepts GeoJSON if the connector starts returning structured data).

## Shared reports

Reports are stored with the artifact's `db` capability: one document per user at `reports/<userId>` holding `{items:[{t, lon, lat, at, id}]}`. Everyone signed in can read all reports; each person writes only their own document. Reports expire by type (2 h for police and traffic, 3 h for crashes and hazards, 24 h for closures, 72 h for construction). Outside Claude, the page falls back to reports saved in the browser.

Speed limits are typical values: each state's usual interstate limit, capped at 65 mph near big cities, with lower values for US and state highways. Posted limits need a real speed-limit data source.

## Estimated numbers

These are estimates, not official figures, and the app labels them:
- A station's max kW when the DOE data lists no power (52 of 19,045 stations in the Dec 10, 2026 data): the network's typical figure (250 Tesla, 350 Electrify America, 150 others), shown as "about … (estimate)"
- A car's charge port when you haven't set it (the two sample cars come set: Sierra EV CCS port + NACS adapter, EV9 NACS port + CCS adapter): guessed from the make (Tesla → NACS, Nissan Leaf before 2026 → CHAdeMO, everything else → CCS), shown as "guessed"
- The detour to a station: 2 × its distance from the highway line at about 40 mph
- Without `chargers.json`: charge stops are evenly spaced estimated spots, not stations
- A trailer's height until you set it: a typical figure for its type (for example 11 ft for a travel trailer), labeled "typical for this type, set yours"
- The bridge check adds a 6 in safety margin to the trailer height. National Bridge Inventory heights are measured minimums, not the posted sign, which is usually a few inches lower. The road under a bridge is read from a text description ("I-65", "Route 101", "AL - 149"), so some matches are inferred: "Route 101" with no system given matches any highway numbered 101 at that spot. Clearances listed over a bridge's own deck, and Interstates listed under 13 ft 6 in (21 records), are treated as doubtful: the app warns about them but doesn't reroute. A detour that would make a leg more than about 40% (+45 min) longer isn't taken; the app keeps the direct route and lists each low bridge Clearances are posted heights from OpenStreetMap, which is incomplete: a bridge with no recorded height is not known to be safe

Not available from any source the app uses: live charger availability ("4/6 free") and pull-through stalls. The DOE downloads have neither, so every station shows pull-through "unknown".

## Rebuild the data

```
# Highways and places (Natural Earth, public domain)
curl -LO https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_roads.geojson
curl -LO https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_populated_places_simple.geojson
(cd data-tools && npm i all-the-cities && node build_places.js > ../places_na.json)
python3 data-tools/build_graph.py ne_10m_roads.geojson places_na.json app/net.json

# DC fast chargers (DOE Alternative Fuels Data Center API; DEMO_KEY works for one pull)
NLR_API_KEY=DEMO_KEY python3 data-tools/fetch_chargers.py
# or from the two CSVs at afdc.energy.gov/data_download (Alternative fuel stations, Current, Electric,
# Public, Available): the stations file and the "EV charging units" file, which has kW per plug
python3 data-tools/fetch_chargers.py --file alt_fuel_stations.csv --units alt_fuel_stations_ev_charging_units.csv

# Bridge clearances (National Bridge Inventory CSV from BTS NTAD / geodata.bts.gov)
python3 data-tools/build_bridges.py NTAD_National_Bridge_Inventory.csv

# RV dump, water, diesel, low clearances (OpenStreetMap)
OVERPASS_URL=https://overpass.kumi.systems/api/interpreter python3 data-tools/fetch_osm.py
# or, if no Overpass server works: pip install osmium && python3 data-tools/fetch_osm_geofabrik.py
# or from an export saved at overpass-turbo.eu in a browser (see NEXT_STEPS.md for the query)
python3 data-tools/fetch_osm.py --file export.geojson

# EV catalog (EPA fueleconomy.gov)
curl -LO https://www.fueleconomy.gov/feg/epadata/vehicles.csv.zip && unzip vehicles.csv.zip
python3 data-tools/build_cars.py vehicles.csv app/cars.json

# State outlines
cd data-tools && npm i us-atlas@3.0.1 world-atlas@2.0.2 topojson-client@3.1.0 && node build_base.js
```

## Next steps

- Run `fetch_osm.py` (or the Geofabrik fallback) to ship RV, diesel and clearance data (app support is done; see NEXT_STEPS.md)
- Phone app with live GPS navigation and a street-level map
- Gas, hybrid and diesel vehicles (planned for March)

## Data credits

- Roads: Natural Earth (public domain)
- Places: GeoNames (CC BY 4.0) via all-the-cities
- State outlines: us-atlas (from US Census Bureau cartographic boundaries)
- Vehicle data: US EPA / DOE fueleconomy.gov
- Charging stations: US DOE Alternative Fuels Data Center (developer.nlr.gov)
- Bridge clearances: National Bridge Inventory, Federal Highway Administration (via BTS NTAD)
- RV dump, water, diesel, clearances: © OpenStreetMap contributors (ODbL)
