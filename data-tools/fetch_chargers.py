"""Download every public DC fast charging station in the US and Canada from the
DOE Alternative Fuels Data Center (National Laboratory of the Rockies API) and
write app/chargers.json for the app.

Usage:  NLR_API_KEY=your_key python3 data-tools/fetch_chargers.py
        (DEMO_KEY works for a one-off pull; get a free key at developer.nlr.gov/signup)

Output: list of [lon, lat, max_kw, dc_ports, network_index, plug_mask, vehicle_class, name, city_state, id]
        plug_mask bits: 1 = CCS (J1772COMBO), 2 = NACS (TESLA), 4 = CHAdeMO
        vehicle_class: 0 = unknown/passenger, 1 = medium duty, 2 = heavy duty (larger vehicles fit)
"""
import json, os, sys, urllib.request

KEY = os.environ.get('NLR_API_KEY', 'DEMO_KEY')
URL = ('https://developer.nlr.gov/api/alt-fuel-stations/v1.json?api_key=%s'
       '&fuel_type=ELEC&ev_charging_level=dc_fast&status=E&access=public&country=all&limit=all' % KEY)
OUT = os.path.join(os.path.dirname(__file__), '..', 'app', 'chargers.json')

def max_kw(s):
    best = 0.0
    def walk(x):
        nonlocal best
        if isinstance(x, dict):
            for k, v in x.items():
                if 'power_kw' in k and isinstance(v, (int, float)): best = max(best, float(v))
                else: walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(s.get('ev_charging_units')); walk(s.get('ev_dc_fast_power_kw'))
    if not best:  # fall back on the network's typical figure
        net = (s.get('ev_network') or '').lower()
        best = 250 if 'tesla' in net else 350 if 'electrify' in net else 150
    return round(best)

def main():
    print('downloading', URL.replace(KEY, '***'), file=sys.stderr)
    with urllib.request.urlopen(URL, timeout=600) as r: data = json.load(r)
    st = data['fuel_stations']; nets = []; out = []
    for s in st:
        if s.get('latitude') is None: continue
        plugs = s.get('ev_connector_types') or []
        mask = (1 if 'J1772COMBO' in plugs else 0) | (2 if 'TESLA' in plugs else 0) | (4 if 'CHADEMO' in plugs else 0)
        if not mask: continue
        net = s.get('ev_network') or 'Non-Networked'
        if net not in nets: nets.append(net)
        vc = {'MD': 1, 'HD': 2}.get((s.get('maximum_vehicle_class') or '').upper(), 0)
        out.append([round(s['longitude'], 5), round(s['latitude'], 5), max_kw(s), int(s.get('ev_dc_fast_num') or 0),
                    nets.index(net), mask, vc, s.get('station_name', ''), '%s, %s' % (s.get('city', ''), s.get('state', '')), s.get('id')])
    json.dump({'networks': nets, 'stations': out}, open(OUT, 'w'), separators=(',', ':'))
    print(len(out), 'stations,', len(nets), 'networks ->', OUT, file=sys.stderr)

if __name__ == '__main__': main()
