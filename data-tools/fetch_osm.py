"""Pull RV dump stations, RV water fill points, diesel fuel stations and low
road clearances (bridges/overpasses with a posted max height) from OpenStreetMap
via an Overpass API server, tile by tile, and write app/poi.json.

Usage:  OVERPASS_URL=https://overpass.kumi.systems/api/interpreter python3 data-tools/fetch_osm.py
Output: {"dump":[[lon,lat,name]], "water":[[lon,lat,name]], "diesel":[[lon,lat,name,truck]],
         "clear":[[lon,lat,height_ft,ref,name,way_id]], "fetched":"YYYY-MM-DD", "source":"..."}
        clearances from 6 to 20 ft on public roads (not service roads or parking); height is the
        posted maxheight, or maxheight:physical when only that is tagged. ref is the road's route
        numbers (e.g. "I 5;US 101") so the app can tell a clearance ON the route from a road passing under it.
Fallback: data-tools/fetch_osm_geofabrik.py (Geofabrik extracts) writes the same file.
Or:     python3 data-tools/fetch_osm.py --file export.geojson [more files...]
        converts an export saved from overpass-turbo.eu in a browser (GeoJSON or raw Overpass JSON).
Note:   OpenStreetMap is incomplete. A bridge with no recorded height is NOT known to be safe.
"""
import datetime, json, os, re, sys, time, urllib.parse, urllib.request

URL = os.environ.get('OVERPASS_URL', 'https://overpass.kumi.systems/api/interpreter')
OUT = os.path.join(os.path.dirname(__file__), '..', 'app', 'poi.json')
# 5x5 degree tiles over the lower 48, southern Canada and Alaska roads
TILES = [(s, w, s + 5, w + 5) for s in range(24, 60, 5) for w in range(-125, -65, 5)]
Q = '''[out:json][timeout:180];
(
  nwr["amenity"="sanitary_dump_station"]({b});
  nwr["amenity"="water_point"]({b});
  nwr["amenity"="fuel"]["fuel:diesel"="yes"]({b});
  way["highway"]["maxheight"]({b});
  way["highway"]["maxheight:physical"]({b});
  node["maxheight"]({b});
);
out center tags;'''

def feet(v):
    v = (v or '').strip().lower()
    m = re.match(r"(\d+)\s*'\s*(\d+)?", v)
    if m: return int(m.group(1)) + int(m.group(2) or 0) / 12
    m = re.match(r'([\d.]+)\s*(m)?$', v)
    if m: return float(m.group(1)) * 3.28084
    m = re.match(r'([\d.]+)\s*ft', v)
    return float(m.group(1)) if m else None

SKIP_HW = {'service', 'parking_aisle', 'track', 'footway', 'cycleway', 'path', 'pedestrian', 'steps'}

def classify(t, lon, lat, out, eid=''):
    """Add one OSM element (tags t at lon/lat) to out. Shared with fetch_osm_geofabrik.py."""
    p = [round(lon, 5), round(lat, 5)]; name = t.get('name', '')
    if t.get('amenity') == 'sanitary_dump_station': out['dump'].append(p + [name])
    elif t.get('amenity') == 'water_point': out['water'].append(p + [name])
    elif t.get('amenity') == 'fuel' and t.get('fuel:diesel') == 'yes':
        out['diesel'].append(p + [name or t.get('brand', ''), 1 if t.get('hgv') in ('yes', 'designated') else 0])
    elif 'maxheight' in t or 'maxheight:physical' in t:
        if t.get('highway') in SKIP_HW: return
        h = feet(t.get('maxheight')) or feet(t.get('maxheight:physical'))
        if h and 6 < h < 20: out['clear'].append(p + [round(h, 2), t.get('ref', ''), name, eid])

def empty(): return {'dump': [], 'water': [], 'diesel': [], 'clear': []}

def save(out, source):
    out['fetched'] = datetime.date.today().isoformat(); out['source'] = source
    json.dump(out, open(OUT, 'w'), separators=(',', ':'))
    print({k: len(v) for k, v in out.items() if isinstance(v, list)}, '->', OUT, file=sys.stderr)

def run(q):
    body = urllib.parse.urlencode({'data': q}).encode()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, body), timeout=400) as r: return json.load(r)
        except Exception as e:
            print('  retry', attempt + 1, e, file=sys.stderr); time.sleep(30)
    return {'remark': 'failed after 3 tries'}

def centre(g):
    """A representative lon/lat for a GeoJSON geometry (point, or the mean of its first ring/line)."""
    t, c = g.get('type'), g.get('coordinates')
    if t == 'Point': return c[0], c[1]
    while c and isinstance(c[0][0], list): c = c[0]
    if not c: return None
    return sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)

def from_files(paths):
    out = empty(); seen = set()
    for path in paths:
        d = json.load(open(path, encoding='utf-8'))
        if 'elements' in d:
            items = [(e.get('tags', {}), e.get('lon') or e.get('center', {}).get('lon'), e.get('lat') or e.get('center', {}).get('lat'),
                      '%s/%s' % (e.get('type'), e.get('id'))) for e in d['elements']]
        else:
            items = []
            for f in d.get('features', []):
                pr = f.get('properties') or {}; tags = pr.get('tags') or {k: v for k, v in pr.items() if not k.startswith('@') and k not in ('id', 'type', 'meta', 'relations')}
                c = centre(f.get('geometry') or {})
                if c: items.append((tags, c[0], c[1], str(pr.get('@id') or f.get('id') or '')))
        for tags, lon, lat, eid in items:
            if lon is None or lat is None or eid in seen: continue
            seen.add(eid); classify(tags, lon, lat, out, eid)
    save(out, 'OpenStreetMap export (' + ', '.join(os.path.basename(p) for p in paths) + ')')

def main():
    if sys.argv[1:2] == ['--file']: return from_files(sys.argv[2:])
    out = empty(); seen = set(); failed = 0
    for i, (s, w, n, e) in enumerate(TILES):
        print('tile', i + 1, '/', len(TILES), file=sys.stderr)
        res = run(Q.format(b='%s,%s,%s,%s' % (s, w, n, e)))
        if res.get('remark') or 'elements' not in res:
            failed += 1; print('  tile failed:', res.get('remark', 'no data'), file=sys.stderr)
        for el in res.get('elements', []):
            key = (el['type'], el['id'])
            if key in seen: continue
            seen.add(key); t = el.get('tags', {})
            lat = el.get('lat') or el.get('center', {}).get('lat'); lon = el.get('lon') or el.get('center', {}).get('lon')
            if lat is None: continue
            classify(t, lon, lat, out, '%s/%s' % (el['type'], el['id']))
        time.sleep(5)
    if failed: print('WARNING:', failed, 'tiles returned errors; the file is incomplete', file=sys.stderr)
    save(out, 'OpenStreetMap via ' + URL)

if __name__ == '__main__': main()
