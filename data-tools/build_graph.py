import json, math, sys, collections
src = sys.argv[1]; places = sys.argv[2]; out = sys.argv[3]
d = json.load(open(src))
STATE_LVL = {'Interstate': 'I-', 'Federal': 'US-', 'State': 'SR-'}
lines = []
for f in d['features']:
    p = f['properties']
    if p.get('sov_a3') not in ('USA','CAN','MEX') or p.get('type') == 'Ferry Route':
        continue
    g = f['geometry']
    parts = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
    nm = p.get('name') or ''
    pre = STATE_LVL.get(p.get('level'), '') if p.get('sov_a3')=='USA' else ('Hwy ' if nm and nm.isdigit() else '')
    name = (pre + nm) if nm and pre else nm
    major = (2 if p.get('level')=='Interstate' or p.get('expressway')==1 else 1) if p.get('type') in ('Major Highway', 'Beltway', 'Bypass') else 0
    for pt in parts:
        pts = [(x, y) for x, y in pt if -170 < x < -50 and 14 < y < 72]
        if len(pts) >= 2:
            # Natural Earth labels I-210 (Sylmar to Pomona) as I-215; the real I-215 is east of -117.5
            if name == 'I-215' and max(x for x, y in pts) < -117.75: name = 'I-210'
            lines.append((pts, name, major))

def simplify(pts, tol):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]
    dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy) or 1e-12
    best, bi = 0, 0
    for i in range(1, len(pts)-1):
        x, y = pts[i]
        dd = abs(dy*(x-a[0]) - dx*(y-a[1]))/L if L > 1e-12 else math.hypot(x-a[0], y-a[1])
        if dd > best: best, bi = dd, i
    if best > tol:
        return simplify(pts[:bi+1], tol)[:-1] + simplify(pts[bi:], tol)
    return [a, b]

G = 0.012  # snap grid in degrees (~0.8 mi)
key2id = {}; nodes = []
def nid(x, y):
    k = (round(x/G), round(y/G))
    if k in key2id: return key2id[k]
    # check neighbours so near-misses across cell borders merge
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            kk = (k[0]+dx, k[1]+dy)
            if kk in key2id:
                n = key2id[kk]; key2id[k] = n; return n
    key2id[k] = len(nodes); nodes.append((x, y)); return key2id[k]

seqs = []
for pts, name, major in lines:
    s = simplify(pts, 0.004)
    ids = []
    for x, y in s:
        i = nid(x, y)
        if not ids or ids[-1] != i: ids.append(i)
    if len(ids) >= 2: seqs.append((ids, name, major))

def hav(a, b):
    R = 3958.8; r = math.pi/180
    dl = (b[1]-a[1])*r; dg = (b[0]-a[0])*r
    x = math.sin(dl/2)**2 + math.cos(a[1]*r)*math.cos(b[1]*r)*math.sin(dg/2)**2
    return 2*R*math.asin(math.sqrt(x))

deg = collections.Counter()
for ids, _, _ in seqs:
    for i in ids: deg[i] += 1
    deg[ids[0]] += 0
# connect dangling endpoints to nearest other node within 4 miles
grid = collections.defaultdict(list)
for i, (x, y) in enumerate(nodes): grid[(int(x//0.1), int(y//0.1))].append(i)
ends = collections.Counter()
for ids, _, _ in seqs:
    ends[ids[0]] += 1; ends[ids[-1]] += 1
adjset = collections.defaultdict(set)
for ids, _, _ in seqs:
    for a, b in zip(ids, ids[1:]): adjset[a].add(b); adjset[b].add(a)
links = []
nodename=collections.defaultdict(set)
for ids,name,_ in seqs:
    for i in ids: nodename[i].add(name)
# 1) join broken ends of the same named highway (gaps up to 6 miles), whatever else meets there
seqof=collections.defaultdict(set)
for k,(ids,name,_) in enumerate(seqs):
    for i in ids: seqof[i].add(k)
clsof={}
for ids,name,mj in seqs:
    for i in ids: clsof[(i,name)]=max(clsof.get((i,name),0),mj)
for i in list(ends):
    nm=[n for n in nodename[i] if n]
    if not nm: continue
    x, y = nodes[i]; best, bj = 6.0, None
    for gx in range(int(x//0.1)-1, int(x//0.1)+2):
        for gy in range(int(y//0.1)-1, int(y//0.1)+2):
            for j in grid[(gx, gy)]:
                if j == i or j in adjset[i] or not (nodename[j] & set(nm)) or (seqof[j] & seqof[i]): continue
                # must not be part of the same run (avoid closing loops on itself)
                dd = hav(nodes[i], nodes[j])
                if dd < best and dd > 0.05: best, bj = dd, j
    if bj is not None:
        shared=list(nodename[bj] & set(nm))[0]
        links.append([i, bj, clsof.get((i,shared),1)]); adjset[i].add(bj); adjset[bj].add(i)
# 2) any remaining dangling end: nearest other road within 4 miles
for i in list(ends):
    if len(adjset[i]) != 1: continue
    x, y = nodes[i]; best, bj = 4.0, None
    for gx in range(int(x//0.1)-1, int(x//0.1)+2):
        for gy in range(int(y//0.1)-1, int(y//0.1)+2):
            for j in grid[(gx, gy)]:
                if j == i or j in adjset[i]: continue
                dd = hav(nodes[i], nodes[j])
                if dd < best: best, bj = dd, j
    if bj is not None: links.append([i, bj, -1])

# components
par = list(range(len(nodes)))
def find(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for ids, _, _ in seqs:
    for a, b in zip(ids, ids[1:]): par[find(a)] = find(b)
for a, b, *_ in links: par[find(a)] = find(b)
comp = collections.Counter(find(i) for i in range(len(nodes)))
print('nodes', len(nodes), 'seqs', len(seqs), 'links', len(links), 'largest comp', comp.most_common(3))

# places: every city/town with population >= 1000 in US, Canada, Mexico (GeoNames via all-the-cities)
pl=[[c['name'],c['st'],c['lon'],c['lat'],c['pop']] for c in json.load(open(places))]
print('places', len(pl))
json.dump({'n': [v for x, y in nodes for v in (round(x*1000), round(y*1000))],
           's': [[ids, name, major] for ids, name, major in seqs],
           'l': links, 'p': pl}, open(out, 'w'), separators=(',', ':'))
