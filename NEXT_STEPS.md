# Next steps

## 1. Real charging stations (needs developer.nlr.gov allowed)
NREL's API moved to developer.nlr.gov on May 29, 2026 (same API, new domain).
Run `python3 data-tools/fetch_chargers.py` to write `app/chargers.json`: every public DC fast charger
in the US and Canada with network, plug types (CCS / NACS / CHAdeMO), max kW, number of fast ports,
and max vehicle class (medium/heavy duty = larger vehicles and trailers likely fit).

Then in the app:
- Charger pins with the port count on the icon (for example "6"), network color, plug badges.
- Planner candidates = real stations within ~1.5 mi of the route that match the car's plug
  (NACS cars: NACS + CCS with adapter; CCS cars: CCS + Tesla Superchargers open to all with adapter, user setting).
- Charge time uses min(station kW, car kW).
- Live availability ("4/6") is not in this dataset; it needs a live feed (Google Places API EV charge options) in the phone app.

## 2. RV + towing data (needs an Overpass server or download.geofabrik.de)
overpass-api.de bans shared cloud servers. `overpass.kumi.systems` is allowed but its database was down
on Dec 9, 2026. Run `python3 data-tools/fetch_osm.py` when it is up to write `app/poi.json`:
RV dump stations, water fill points, diesel stations (truck stops flagged), and low clearances under 15 ft.
Fallback: Geofabrik state extracts + `osmium tags-filter` for the same tags.

Then in the app:
- Dump, water and diesel icons on the map and next to each stop.
- Warn when a route passes a clearance lower than the selected trailer's height + 6 in, and route around it.
