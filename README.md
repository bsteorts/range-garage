# Range Garage

A map-first EV road-trip planner for households with more than one EV, and for towing.

- Full-screen highway map with real routing (Dijkstra over the US highway network)
- "I can charge here" switches for home, hotels and rentals, so the plan skips fast chargers you don't need
- Charging stops planned from battery size, efficiency, charging curve, weather, speed and trailer
- Garage of every EV on sale (EPA data, 2025 to 2027 model years, all trims, batteries and drivetrains)
- Trailers: 14 types with weight and length; towing energy model
- Free tier (1 car, 1 trailer) and Plus preview (more cars and trailers, car comparison)
- Start trip: follows device GPS where available (simulated drive otherwise) with a guide-sign banner, next-charge prompt, live battery estimate and a typical speed limit sign
- Waze-style driver reports (traffic, police, crash, construction, stopped vehicle, hazard, road closed), shared between users and shown as alerts ahead while driving
- Links near each stop for gas, diesel, RV dump stations and fresh water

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
| `app/cars.json` | EV catalog from EPA: `[make, model, year, trim, drive, EPA range mi, usable kWh*, highway mi/kWh*, peak kW*]` |
| `data-tools/build_graph.py` | Builds `net.json` from Natural Earth roads and populated places |
| `data-tools/build_cars.py` | Builds `cars.json` from the EPA `vehicles.csv` |
| `data-tools/build_base.js` | Builds `base.json` from us-atlas |

\* Worked out, not published by EPA: usable kWh = EPA range × combined kWh/100 mi × 0.89; highway mi/kWh = 100 ÷ (EPA highway kWh/100 mi × 0.89) × 0.88 for ~65 mph; peak kW is a typical figure per model.

## Shared reports

Reports are stored with the artifact's `db` capability: one document per user at `reports/<userId>` holding `{items:[{t, lon, lat, at, id}]}`. Everyone signed in can read all reports; each person writes only their own document. Reports expire by type (2 h for police and traffic, 3 h for crashes and hazards, 24 h for closures, 72 h for construction). Outside Claude, the page falls back to reports saved in the browser.

Speed limits are typical values: each state's usual interstate limit, capped at 65 mph near big cities, with lower values for US and state highways. Posted limits need a real speed-limit data source.

## Rebuild the data

```
# Highways and places (Natural Earth, public domain)
curl -LO https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_roads.geojson
curl -LO https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_populated_places_simple.geojson
python3 data-tools/build_graph.py ne_10m_roads.geojson ne_10m_populated_places_simple.geojson app/net.json

# EV catalog (EPA fueleconomy.gov)
curl -LO https://www.fueleconomy.gov/feg/epadata/vehicles.csv.zip && unzip vehicles.csv.zip
python3 data-tools/build_cars.py vehicles.csv app/cars.json

# State outlines
cd data-tools && npm i us-atlas@3.0.1 topojson-client@3.1.0 && node build_base.js
```

## Next steps

- Real charging stations from the DOE/NREL station database: network, connectors, max kW, pull-through
- RV dump stations and water fill points from OpenStreetMap
- Phone app with live GPS navigation and a street-level map
- Gas, hybrid and diesel vehicles (planned for March)

## Data credits

- Roads and places: Natural Earth (public domain)
- State outlines: us-atlas (from US Census Bureau cartographic boundaries)
- Vehicle data: US EPA / DOE fueleconomy.gov
