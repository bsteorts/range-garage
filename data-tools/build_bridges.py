"""Low bridge clearances from the National Bridge Inventory (FHWA, via BTS NTAD) -> app/bridges.json

Usage:  python3 data-tools/build_bridges.py NTAD_National_Bridge_Inventory.csv
        (download: BTS NTAD "National Bridge Inventory", CSV)

Two clearances per bridge record (record type 1, the route ON the bridge):
  - under: VERT_CLR_UND_054B when VERT_CLR_UND_REF_054A is "H" (a highway passes under). The road under is
    only described in FEATURES_DESC_006A ("I-65", "US 31", "AL - 149", "MAIN ST"), so route numbers are
    parsed from that text; anything else is a local road with no number.
  - over: MIN_VERT_CLR_010, the clearance over the route carried by the bridge (trusses, portals), with the
    route from ROUTE_PREFIX_005B / ROUTE_NUMBER_005D (1 Interstate, 2 US, 3 state). These figures are often
    inconsistent (e.g. US-101 in Larkspur, CA listed at 12 ft 11 in), so the app only warns about them.
  - The route on the bridge is never taken as the road under it, and "X OVER Y" reads Y.
  - An Interstate listed under 13 ft 6 in is marked advisory (id ending "-a"): the app warns, never detours.
NBI clearances are MEASURED minimums in meters, not the posted sign (signs are usually a few inches lower).
Values under 6 ft are treated as coding errors and dropped; 99.99 m means no limit.

Output: {"clear": [[lon, lat, height_ft, ref, name, id, "NBI"], ...], "max_ft": MAX_FT, "fetched": ..., "source": ...}
        ref uses OpenStreetMap style ("I 65;US 31") so the app matches it to its highway names; "R 101" means
        route 101 of any system (text like "ROUTE 101"), matched to any highway numbered 101 at that spot.
"""
import csv, datetime, json, os, re, sys

MAX_FT = 16.5   # keep clearances below this (covers trailers up to 16 ft with the app's 6 in margin)
OUT = os.path.join(os.path.dirname(__file__), '..', 'app', 'bridges.json')
STATES = ('AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY '
          'NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC').split()
PATS = [
    ('I', re.compile(r'\b(?:I|IH|INTERSTATE)\s*[-\s]?\s*(\d{1,3})\b')),
    ('US', re.compile(r'\b(?:US|U\.\s?S\.?|USH|US\s+HWY|US\s+HIGHWAY|US\s+ROUTE)\s*[-\s]?\s*(\d{1,3})\b')),
    ('SR', re.compile(r'\b(?:SR|SH|STH|TH|S\.R\.|STATE\s+(?:ROUTE|RTE|HWY|HIGHWAY|ROAD)|'
                      + '|'.join(STATES) + r')\s*[-\s.]?\s*(\d{1,4})\b')),
    # "ROUTE 101" / "HWY 5": no system given (California writes US 101 and I-5 this way) -> "R n", any route n
    ('R', re.compile(r'\b(?:(?:NB|SB|EB|WB)\s+)?(?:HWY|HIGHWAY|RTE|ROUTE|RT)\s*[-\s.]?\s*(\d{1,4})\b')),
]

def refs_from_text(t):
    t = (t or '').upper(); out = []
    if re.search(r'\bRA?MPS?\b|ONRA?MP|OFFRA?MP|OFRA?MP|\bEXIT\b|\bC-?D\b|\bCONN(?:ECTOR)?\b|INTERCHANGE', t): return ''   # a ramp under a bridge isn't the main highway
    for p, rx in PATS:
        for m in rx.finditer(t):
            r = '%s %d' % (p, int(m.group(1)))
            if p in ('SR', 'R') and re.search(r'\b(?:I|IH|INTERSTATE|US)\s*[-\s]?\s*%s\b' % m.group(1), t): continue
            if r not in out: out.append(r)
        t = rx.sub(' ', t)   # don't let "I-65" also read as a state route
    return ';'.join(out)

def ref_from_route(prefix, num):
    try: n = int(num)
    except (TypeError, ValueError): return ''
    return {'1': 'I %d', '2': 'US %d', '3': 'SR %d'}.get(prefix, '') % n if prefix in '123' and n else ''

def feet(m):
    try: v = float(m)
    except (TypeError, ValueError): return None
    if v <= 0 or v >= 99: return None
    f = v * 3.28084
    return f if 6 <= f < MAX_FT else None

def main():
    src = sys.argv[1]; out = []; seen = set(); n_under = n_over = 0
    with open(src, encoding='utf-8-sig', newline='') as fh:
        for r in csv.DictReader(fh):
            try: lat, lon = float(r['LATDD']), float(r['LONGDD'])
            except (TypeError, ValueError): continue
            if not (-180 < lon < -50 and 15 < lat < 72): continue
            sid = (r.get('STATE_CODE_001') or '') + '-' + (r.get('STRUCTURE_NUMBER_008') or '').strip()
            if (r.get('VERT_CLR_UND_REF_054A') or '').strip() == 'H':
                h = feet(r.get('VERT_CLR_UND_054B'))
                if h:
                    name = (r.get('FEATURES_DESC_006A') or '').strip().strip("'\"")
                    # "I 89 OVER TH 4": the road under is after OVER; and the bridge's own route can't be the one under it
                    under_txt = re.split(r'\bOVER\b', name.upper())[-1]
                    on = set(ref_from_route(r.get('ROUTE_PREFIX_005B'), r.get('ROUTE_NUMBER_005D')).split(';')) - {''}
                    on |= set(refs_from_text(r.get('FACILITY_CARRIED_007')).split(';')) - {''}
                    refs = ';'.join(x for x in refs_from_text(under_txt).split(';') if x and x not in on
                                    and not any(x.split()[-1] == o.split()[-1] and 'R' in (x.split()[0], o.split()[0]) for o in on))
                    key = (round(lon, 4), round(lat, 4), round(h, 1), name)
                    if key not in seen:
                        seen.add(key); n_under += 1
                        # an Interstate under 13 ft 6 in is almost always a coding error: mark advisory ('-a')
                        adv = h < 13.5 and any(x.startswith('I ') for x in refs.split(';'))
                        out.append([round(lon, 5), round(lat, 5), round(h, 2), refs, name.title(), sid + ('-a' if adv else '-u'), 'NBI'])
            h = feet(r.get('MIN_VERT_CLR_010'))
            if h:
                name = (r.get('FACILITY_CARRIED_007') or '').strip().strip("'\"")
                ref = ref_from_route(r.get('ROUTE_PREFIX_005B'), r.get('ROUTE_NUMBER_005D')) or refs_from_text(name)
                key = (round(lon, 4), round(lat, 4), round(h, 1), name)
                if key not in seen:
                    seen.add(key); n_over += 1
                    out.append([round(lon, 5), round(lat, 5), round(h, 2), ref, name.title(), sid + '-o', 'NBI'])
    json.dump({'clear': out, 'max_ft': MAX_FT, 'fetched': datetime.date.today().isoformat(),
               'source': 'National Bridge Inventory (FHWA), via BTS NTAD'}, open(OUT, 'w'), separators=(',', ':'))
    with_ref = sum(1 for c in out if c[3])
    print(len(out), 'clearances under %.1f ft ->' % MAX_FT, OUT, file=sys.stderr)
    print('  under bridges:', n_under, ' over bridge decks:', n_over, ' with a route number:', with_ref, file=sys.stderr)

if __name__ == '__main__': main()
