"""Pull RV dump stations, RV water fill points, diesel fuel stations and low
road clearances (bridges/overpasses with a posted max height) from OpenStreetMap
via an Overpass API server, tile by tile, and write app/poi.json.

Usage:  OVERPASS_URL=https://overpass.kumi.systems/api/interpreter python3 data-tools/fetch_osm.py
Output: {"dump":[[lon,lat,name]], "water":[[lon,lat,name]], "diesel":[[lon,lat,name,truck]],
         "clear":[[lon,lat,height_ft,road]]}   clearances only below 15 ft are kept
Note:   OpenStreetMap is incomplete. A bridge with no recorded height is NOT known to be safe.
"""
import json, os, re, sys, time, urllib.parse, urllib.request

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

def run(q):
    body = urllib.parse.urlencode({'data': q}).encode()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, body), timeout=400) as r: return json.load(r)
        except Exception as e:
            print('  retry', attempt + 1, e, file=sys.stderr); time.sleep(30)
    return {'elements': []}

def main():
    out = {'dump': [], 'water': [], 'diesel': [], 'clear': []}; seen = set()
    for i, (s, w, n, e) in enumerate(TILES):
        print('tile', i + 1, '/', len(TILES), file=sys.stderr)
        for el in run(Q.format(b='%s,%s,%s,%s' % (s, w, n, e))).get('elements', []):
            key = (el['type'], el['id'])
            if key in seen: continue
            seen.add(key); t = el.get('tags', {})
            lat = el.get('lat') or el.get('center', {}).get('lat'); lon = el.get('lon') or el.get('center', {}).get('lon')
            if lat is None: continue
            p = [round(lon, 5), round(lat, 5)]; name = t.get('name', '')
            if t.get('amenity') == 'sanitary_dump_station': out['dump'].append(p + [name])
            elif t.get('amenity') == 'water_point': out['water'].append(p + [name])
            elif t.get('amenity') == 'fuel': out['diesel'].append(p + [name or t.get('brand', ''), 1 if t.get('hgv') in ('yes', 'designated') else 0])
            elif 'maxheight' in t:
                h = feet(t['maxheight'])
                if h and 6 < h < 15: out['clear'].append(p + [round(h, 2), t.get('ref') or t.get('name', '')])
        time.sleep(5)
    json.dump(out, open(OUT, 'w'), separators=(',', ':'))
    print({k: len(v) for k, v in out.items()}, '->', OUT, file=sys.stderr)

if __name__ == '__main__': main()
