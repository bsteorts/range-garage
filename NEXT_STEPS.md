# Next steps

## 1. Real charging stations (needs developer.nlr.gov allowed)
NREL's API moved to developer.nlr.gov on May 29, 2026 (same API, new domain).
Run `python3 data-tools/fetch_chargers.py` to write `app/chargers.json`: every public DC fast charger
in the US and Canada with network, plug types (CCS / NACS / CHAdeMO), max kW, number of fast ports,
and max vehicle class (medium/heavy duty = larger vehicles and trailers likely fit).

**Status (Dec 9, 2026): app side done on branch `real-chargers`; data not fetched yet.**
developer.nlr.gov is still refused by the session's network proxy, even after it was added to the
allowed domains (the change probably applies only to new sessions). Next session: run the script,
check the printed counts (stations, estimated kW, pull-through known), commit `app/chargers.json`,
and publish it with the app.

Done in the app (turns on automatically when `app/chargers.json` exists):
- Charger icons with the fast-charger count, network color, faded when the plug doesn't fit; dots when zoomed out.
- Tap for network, plug types, max kW (marked "estimate" when the record has none), charger count,
  pull-through icon (yes / no / unknown) and medium/heavy-duty vehicle class.
- Planner uses only real stations within 1.5 mi of the route that fit the car's port; per-car
  "Charge port" setting (guessed from make until set); "Plug adapter" rule adds the other plug.
- Charge time uses min(station kW, car's curve); clear warning when a leg has no fitting station.

Still open:
- Live availability ("4/6") is not in the DOE data. A live feed is needed (per-network OCPI feeds,
  which NEVI-funded stations must publish, or a commercial API).
- Pull-through: the DOE record may not carry it for most stations; those show "unknown".
- Tesla Superchargers open to other brands aren't separated from Tesla-only sites in the DOE data.

## 2. RV + towing data (needs an Overpass server or download.geofabrik.de)
overpass-api.de bans shared cloud servers. `overpass.kumi.systems` is allowed but its database was down
on Dec 9, 2026. Run `python3 data-tools/fetch_osm.py` when it is up to write `app/poi.json`:
RV dump stations, water fill points, diesel stations (truck stops flagged), and low clearances under 15 ft.
Fallback: Geofabrik state extracts + `osmium tags-filter` for the same tags.

Then in the app:
- Dump, water and diesel icons on the map and next to each stop.
- Warn when a route passes a clearance lower than the selected trailer's height + 6 in, and route around it.
