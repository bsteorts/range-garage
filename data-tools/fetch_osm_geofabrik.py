"""Fallback for fetch_osm.py when no Overpass server is usable: download Geofabrik extracts
(.osm.pbf) and pull the same tags locally with pyosmium. Writes the same app/poi.json.

Usage:  pip install osmium
        python3 data-tools/fetch_osm_geofabrik.py                 # all US states + Canada provinces
        python3 data-tools/fetch_osm_geofabrik.py us/california   # one or more regions
        python3 data-tools/fetch_osm_geofabrik.py --files a.osm.pbf b.osm.pbf   # already downloaded
Extracts are cached in ./osm_cache (large: the US and Canada together are well over 10 GB).
Regions are processed one at a time to keep memory use reasonable.
"""
import os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_osm import classify, empty, save
import osmium

BASE = 'https://download.geofabrik.de/north-america/'
US = ('alabama alaska arizona arkansas norcal socal colorado connecticut delaware district-of-columbia florida '
      'georgia idaho illinois indiana iowa kansas kentucky louisiana maine maryland massachusetts michigan '
      'minnesota mississippi missouri montana nebraska nevada new-hampshire new-jersey new-mexico new-york '
      'north-carolina north-dakota ohio oklahoma oregon pennsylvania rhode-island south-carolina south-dakota '
      'tennessee texas utah vermont virginia washington west-virginia wisconsin wyoming').split()
US = ['us/california/' + s if s in ('norcal', 'socal') else 'us/' + s for s in US]
CA = ['canada/' + p for p in ('alberta british-columbia manitoba new-brunswick newfoundland-and-labrador '
      'nova-scotia ontario prince-edward-island quebec saskatchewan').split()]
CACHE = 'osm_cache'

def want(o):
    t = o.tags
    a = t.get('amenity')
    if a in ('sanitary_dump_station', 'water_point'): return True
    if a == 'fuel' and t.get('fuel:diesel') == 'yes': return True
    return ('maxheight' in t or 'maxheight:physical' in t) and ('highway' in t or o.is_node())

def process(path, out, seen):
    fp = osmium.FileProcessor(path).with_locations().with_filter(osmium.filter.EntityFilter(osmium.osm.NODE | osmium.osm.WAY))
    for o in fp:
        if not o.tags or not want(o): continue
        key = ('n' if o.is_node() else 'w') + str(o.id)
        if key in seen: continue
        if o.is_node():
            if not o.location.valid(): continue
            lon, lat = o.location.lon, o.location.lat
        else:
            pts = [n.location for n in o.nodes if n.location.valid()]
            if not pts: continue
            m = pts[len(pts) // 2]; lon, lat = m.lon, m.lat   # a point on the way (like Overpass "center")
        seen.add(key)
        classify(dict(o.tags), lon, lat, out, key)

def main():
    a = sys.argv[1:]
    if a[:1] == ['--files']: files = a[1:]
    else:
        os.makedirs(CACHE, exist_ok=True); files = []
        for r in (a or US + CA):
            f = os.path.join(CACHE, r.replace('/', '_') + '-latest.osm.pbf')
            if not os.path.exists(f):
                print('downloading', BASE + r + '-latest.osm.pbf', file=sys.stderr)
                urllib.request.urlretrieve(BASE + r + '-latest.osm.pbf', f + '.part'); os.replace(f + '.part', f)
            files.append(f)
    out, seen = empty(), set()
    for f in files:
        print('reading', f, file=sys.stderr); process(f, out, seen)
    save(out, 'OpenStreetMap via Geofabrik extracts')

if __name__ == '__main__': main()
