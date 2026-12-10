"""Download every public DC fast charging station in the US and Canada from the
DOE Alternative Fuels Data Center (National Laboratory of the Rockies API) and
write app/chargers.json for the app.

Usage:  NLR_API_KEY=your_key python3 data-tools/fetch_chargers.py
        python3 data-tools/fetch_chargers.py --file stations.json   # API response saved from a browser,
                                                                    # or the afdc.energy.gov/data_download JSON/CSV
        (the data_download file includes Level 2 stations; only stations with DC fast ports are kept)
        python3 data-tools/fetch_chargers.py --file stations.csv --units ev_charging_units.csv
        (the "EV charging units" download lists every charger with its power per plug type; with it,
         max kW comes from the data instead of an estimate, and each plug type gets its own max kW)
        (DEMO_KEY works for a one-off pull; get a free key at developer.nlr.gov/signup)

Output: {"networks": [...], "stations": [[lon, lat, max_kw, dc_ports, network_index, plug_mask,
         vehicle_class, name, city_state, id, kw_estimated, pull_through, [kw_ccs, kw_nacs, kw_chademo]], ...],
         "fetched": "YYYY-MM-DD"}   (the per-plug kW list is 0 when no units file was given; 0 inside it = not listed)
        plug_mask bits: 1 = CCS (J1772COMBO), 2 = NACS (TESLA), 4 = CHAdeMO
        vehicle_class: 0 = not stated, 1 = medium duty, 2 = heavy duty (from maximum_vehicle_class)
        kw_estimated: 1 when the station record has no power figure and max_kw is the network's
                      typical figure (an ESTIMATE, shown as "about" in the app), else 0
        pull_through: 1 yes, 0 no, -1 unknown. Only set when the record carries an explicit
                      pull-through field; vehicle class is never used to guess it.
        Live availability ("4/6 free") is not in this dataset.
"""
import csv, datetime, json, os, re, sys, urllib.request

KEY = os.environ.get('NLR_API_KEY', 'DEMO_KEY')
URL = ('https://developer.nlr.gov/api/alt-fuel-stations/v1.json?api_key=%s'
       '&fuel_type=ELEC&ev_charging_level=dc_fast&status=E&access=public&country=all&limit=all' % KEY)
OUT = os.path.join(os.path.dirname(__file__), '..', 'app', 'chargers.json')

def max_kw(s):
    """Return (kw, estimated)."""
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
        return (250 if 'tesla' in net else 350 if 'electrify' in net else 150), 1
    return round(best), 0

def pull_through(s):
    """1/0 from any explicit pull-through field in the record, else -1 (unknown)."""
    for k, v in s.items():
        if 'pull' not in k.lower(): continue
        if isinstance(v, bool): return int(v)
        if isinstance(v, (int, float)) and v in (0, 1): return int(v)
        if isinstance(v, str) and v.strip().lower() in ('y', 'yes', 'true'): return 1
        if isinstance(v, str) and v.strip().lower() in ('n', 'no', 'false'): return 0
    return -1

CSV_ALIASES = {'ev_dc_fast_count': 'ev_dc_fast_num', 'ev_dc_fast_charger_num': 'ev_dc_fast_num'}

def load_file(path):
    """API JSON ({fuel_stations: [...]}), a bare JSON list, or the Data Download CSV."""
    if path.lower().endswith('.csv'):
        rows = []
        with open(path, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                d = {}
                for k, v in r.items():
                    if k is None: continue
                    k = re.sub(r'[^a-z0-9]+', '_', k.strip().lower()).strip('_'); k = CSV_ALIASES.get(k, k)
                    v = (v or '').strip()
                    if k in ('latitude', 'longitude'): v = float(v) if v else None
                    elif k == 'ev_connector_types': v = v.split()
                    d[k] = v
                rows.append(d)
        return {'fuel_stations': rows}
    data = json.load(open(path, encoding='utf-8'))
    return {'fuel_stations': data} if isinstance(data, list) else data

NET_NAMES = {'eVgo Network': 'EVgo', 'ChargePoint Network': 'ChargePoint', 'Blink Network': 'Blink', 'RED_E': 'Red E',
             'FORD_CHARGE': 'Ford Charge', 'BCHYDRO': 'BC Hydro', 'RIVIAN_ADVENTURE': 'Rivian Adventure Network',
             'SHELL_RECHARGE': 'Shell Recharge', 'BP_PULSE': 'bp pulse', 'MERCEDES_BENZ': 'Mercedes-Benz',
             'CIRCLE_K': 'Circle K', 'COUCHE_TARD': 'Couche-Tard', 'IONNA': 'IONNA', 'CHARGELAB': 'ChargeLab',
             'SWTCH': 'SWTCH', 'EVGATEWAY': 'EV Gateway', 'NOODOE': 'Noodoe', 'APPLEGREEN': 'Applegreen',
             'SYNERGEV': 'SynergEV', 'VIALYNK': 'Vialynk', 'ZEFNET': 'ZEF Network', 'RACETRAC': 'RaceTrac',
             'POWERFLEX': 'PowerFlex', 'WALMART': 'Walmart', 'UNIVERSAL': 'Universal', 'AUTEL': 'Autel',
             'REVEL': 'Revel', 'HYPERFUEL': 'Hyperfuel', 'SURECHARGE': 'SureCharge', 'QUICKCHARGE': 'QuickCharge', 'ELECTRIC_ERA': 'Electric Era', 'NAYAX_ENERGY': 'Nayax Energy', 'AMPUP': 'AmpUp'}

def net_name(n):
    """Readable network name: known names, else AFDC codes like DIRT_ROAD -> Dirt Road."""
    if n in NET_NAMES: return NET_NAMES[n]
    if re.fullmatch(r'[A-Z0-9_]+', n) and '_' in n:   # multi-word codes; single-word codes stay as published
        return ' '.join(w if w in ('EV', 'EVC', 'US') else w.capitalize() for w in n.split('_'))
    return n

def load_units(path):
    """station id -> [max CCS kW, max NACS (J3400) kW, max CHAdeMO kW] from the charging-units CSV."""
    out = {}
    with open(path, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            k = out.setdefault(str(r.get('ID')), [0, 0, 0])
            for i, p in enumerate(('CCS', 'J3400', 'CHAdeMO')):
                if (r.get('EV %s Connector Count' % p) or '0') in ('', '0'): continue
                try: k[i] = max(k[i], round(float(r.get('EV %s Power Output (kW)' % p) or 0)))
                except ValueError: pass
    return out

def main():
    a = sys.argv[1:]
    units = load_units(a[a.index('--units') + 1]) if '--units' in a else None
    if a[:1] == ['--file']:
        data = load_file(a[1])
    else:
        print('downloading', URL.replace(KEY, '***'), file=sys.stderr)
        with urllib.request.urlopen(URL, timeout=600) as r: data = json.load(r)
    st = data['fuel_stations']; nets = []; out = []
    for s in st:
        if s.get('latitude') is None: continue
        try: dc = int(float(s.get('ev_dc_fast_num') or 0))
        except ValueError: dc = 0
        if not dc: continue   # Level 2 only (the data_download file has these)
        plugs = s.get('ev_connector_types') or []
        mask = (1 if 'J1772COMBO' in plugs else 0) | (2 if 'TESLA' in plugs else 0) | (4 if 'CHADEMO' in plugs else 0)
        if not mask: continue
        net = net_name(s.get('ev_network') or 'Non-Networked')
        if net not in nets: nets.append(net)
        vc = {'MD': 1, 'HD': 2}.get((s.get('maximum_vehicle_class') or '').upper(), 0)
        kw, est = max_kw(s)
        per = units.get(str(s.get('id'))) if units else None
        if per and max(per): kw, est = max(per), 0
        out.append([round(s['longitude'], 5), round(s['latitude'], 5), kw, dc,
                    nets.index(net), mask, vc, s.get('station_name', ''), '%s, %s' % (s.get('city', ''), s.get('state', '')), s.get('id'),
                    est, pull_through(s), per or 0])
    json.dump({'networks': nets, 'stations': out, 'fetched': datetime.date.today().isoformat()},
              open(OUT, 'w'), separators=(',', ':'))
    n_est = sum(r[10] for r in out); n_pt = sum(1 for r in out if r[11] >= 0)
    print(len(out), 'stations,', len(nets), 'networks ->', OUT, file=sys.stderr)
    print('  max kW estimated (no power in record):', n_est, file=sys.stderr)
    if units: print('  stations missing from the units file:', sum(1 for r in out if not r[12]), file=sys.stderr)
    print('  pull-through known:', n_pt, '(the rest show "unknown")', file=sys.stderr)

if __name__ == '__main__': main()
