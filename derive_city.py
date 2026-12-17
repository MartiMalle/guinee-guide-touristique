src=open('mkcky.py').read()
def r(a,b,n=1):
    global src
    c=src.count(a)
    assert c==n,(c,a[:60]); src=src.replace(a,b)
r('''"""Build cky.json: a detailed street map of Conakry (land, islands, mangroves, communes, quartiers, every street, public places)."""''',
'''"""Build city/<key>.json (+ .bld building footprints): detailed street maps of Grand Conakry and the regional capitals.
Usage: python3 mkcity.py <key>   (conakry, kindia, boke, mamou, labe, faranah, kankan, nzerekore)"""''')
r('import json, math, re, sys, pathlib, collections','import json, math, re, sys, pathlib, collections, glob')
r('''HERE = pathlib.Path(__file__).parent
D = HERE / "geo" / "cky"
W0, S0, E0, N0 = -13.90, 9.36, -13.40, 9.76
COSL = math.cos(math.radians(9.56))''','''HERE = pathlib.Path(__file__).parent
CITIES = {
    "conakry": {"dirs": ["geo/cky", "geo/ckyx"], "frame": (-13.90, 9.36, -13.25, 9.92), "view": (-13.87, 9.43, -13.33, 9.84), "bld": "geo/bld/cky_*.json"},
    "kindia": {"dirs": ["geo/city/kindia"], "frame": (-12.94, 9.99, -12.79, 10.12), "view": (-12.90, 10.01, -12.82, 10.09)},
    "boke": {"dirs": ["geo/city/boke"], "frame": (-14.37, 10.88, -14.23, 11.00), "view": (-14.33, 10.91, -14.26, 10.97)},
    "mamou": {"dirs": ["geo/city/mamou"], "frame": (-12.16, 10.32, -12.03, 10.43), "view": (-12.12, 10.35, -12.06, 10.40)},
    "labe": {"dirs": ["geo/city/labe"], "frame": (-12.36, 11.25, -12.21, 11.38), "view": (-12.32, 11.28, -12.25, 11.35)},
    "faranah": {"dirs": ["geo/city/faranah"], "frame": (-10.81, 9.98, -10.68, 10.10), "view": (-10.78, 10.01, -10.71, 10.07)},
    "kankan": {"dirs": ["geo/city/kankan"], "frame": (-9.38, 10.32, -9.23, 10.46), "view": (-9.34, 10.35, -9.27, 10.42)},
    "nzerekore": {"dirs": ["geo/city/nzerekore"], "frame": (-8.89, 7.69, -8.75, 7.82), "view": (-8.86, 7.72, -8.78, 7.79)},
}
KEY = sys.argv[1]
CFG = CITIES[KEY]
CFG.setdefault("bld", f"geo/bld/{KEY}.json")
W0, S0, E0, N0 = CFG["frame"]
COSL = math.cos(math.radians((S0 + N0) / 2))''')
r('''def load(name):
    p = D / f"{name}.json"
    return json.loads(p.read_text())["elements"] if p.exists() and p.stat().st_size > 50 else []''','''def load(*names):
    """Elements of every data dir for these file names, de-duplicated by OSM type and id."""
    out, seen = [], set()
    for d in CFG["dirs"]:
        for name in names:
            p = HERE / d / f"{name}.json"
            if not p.exists() or p.stat().st_size < 50:
                continue
            try:
                els = json.loads(p.read_text())["elements"]
            except Exception:
                print("unreadable", p)
                continue
            for e in els:
                k = (e["type"], e["id"])
                if k not in seen:
                    seen.add(k)
                    out.append(e)
    return out''')
r('''land_u = unary_union(land)''','''land_u = unary_union(land) if coast else FRAME''')
r('''for e in load("land"):
    t = e.get("tags", {})
    n = t.get("natural")''','''for e in load("land", "land2"):
    t = e.get("tags", {})
    n = t.get("natural")''')
r('''    elif ae in ("aerodrome", "apron"):
        k = "airport"
    if k is None:''','''    elif ae in ("aerodrome", "apron"):
        k = "airport"
    elif t.get("amenity") == "marketplace":
        k = "marketa"
    elif lu == "residential":
        k = "resid"
    elif lu in ("commercial", "retail"):
        k = "comm"
    elif lu in ("farmland", "orchard"):
        k = "farm"
    elif lu == "military":
        k = "military"
    elif n == "grassland":
        k = "park"
    if k is None:''')
r('''groups = collections.defaultdict(list)
for e in load("roads"):''','''PAVED = {"asphalt", "paved", "concrete", "concrete:plates", "paving_stones", "sett", "chipseal", "concrete:lanes"}
UNPAVED = {"unpaved", "dirt", "earth", "ground", "gravel", "fine_gravel", "compacted", "sand", "mud", "laterite", "grass", "rock", "pebblestone"}
groups = collections.defaultdict(list)
for e in load("roads"):''')
r('''    groups[(c, t.get("name") or t.get("ref") or "", "b" if t.get("bridge") in ("yes", "viaduct") else "")].append(l)
ROADS = collections.defaultdict(list)
for (c, n, br), ls in groups.items():
    for l in lines_of(linemerge(MultiLineString(ls))):
        a = enc_coords(l.simplify(TOL[c]).coords)
        if a:
            ROADS[c].append([nid(n), a] + ([1] if br else []))''','''    sf = t.get("surface", "")
    sfc = 2 if sf in PAVED else 4 if sf in UNPAVED else 0
    if c == "K" and sfc == 0:
        sfc = 4
    groups[(c, t.get("name") or t.get("ref") or "", (1 if t.get("bridge") in ("yes", "viaduct") else 0) | sfc)].append(l)
ROADS = collections.defaultdict(list)
for (c, n, fl), ls in groups.items():
    for l in lines_of(linemerge(MultiLineString(ls)).intersection(FRAME)):
        a = enc_coords(l.simplify(TOL[c]).coords)
        if a:
            ROADS[c].append([nid(n), a] + ([fl] if fl else []))''')
r('''    if e["type"] != "relation" or t.get("admin_level") not in ("8", "10"):
        continue
    g = area_geom(e)
    if g is None:
        continue''','''    if e["type"] != "relation" or t.get("admin_level") not in ("8", "10") or not t.get("name"):
        continue
    g = area_geom(e)
    if g is None:
        continue
    g = g.intersection(FRAME)
    if g.is_empty or g.area < 1e-7:
        continue''')
r('''    if e["type"] == "node" and t.get("place") in ("suburb", "quarter", "neighbourhood", "village", "hamlet", "town", "islet") and t.get("name"):''',
  '''    if e["type"] == "node" and t.get("place") in ("suburb", "quarter", "neighbourhood", "village", "hamlet", "town", "city", "islet") and t.get("name") and S0 <= e["lat"] <= N0 and W0 <= e["lon"] <= E0:''')
a=src.index('# ---- public places only'); b=src.index('CKY5 = {')
src=src[:a]+open('poi_rules.py').read()+src[b:]
a=src.index('CKY5 = {')
src=src[:a]+open('city_tail.py').read()
open('mkcity.py','w').write(src)
print('mkcity.py written', src.count('\n'), 'lines')
