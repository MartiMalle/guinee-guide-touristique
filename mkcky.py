"""Build cky.json: a detailed street map of Conakry (land, islands, mangroves, communes, quartiers, every street, public places)."""
import json, math, re, sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).with_name("pylib")))
from shapely.geometry import LineString, MultiLineString, Polygon, MultiPolygon, Point, box
from shapely.ops import linemerge, unary_union, polygonize
from shapely.strtree import STRtree

HERE = pathlib.Path(__file__).parent
D = HERE / "geo" / "cky"
W0, S0, E0, N0 = -13.90, 9.36, -13.40, 9.76
COSL = math.cos(math.radians(9.56))
UNIT = 2.0  # metres per unit


def u(lon, lat):
    return (round((lon - W0) * COSL * 111320 / UNIT), round((N0 - lat) * 110574 / UNIT))


def enc_coords(coords):
    out, px_, py_ = [], None, None
    for lon, lat in coords:
        x, y = u(lon, lat)
        if px_ is None:
            out += [x, y]
        elif (x, y) != (px_, py_):
            out += [x - px_, y - py_]
        else:
            continue
        px_, py_ = x, y
    return out if len(out) >= 4 else None


def lines_of(g):
    if g.is_empty:
        return []
    if g.geom_type == "LineString":
        return [g]
    return [x for x in getattr(g, "geoms", []) if x.geom_type == "LineString"]


def polys_of(g):
    if g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    return [x for x in getattr(g, "geoms", []) if x.geom_type == "Polygon"]


def enc_poly(p, tol):
    p = p.simplify(tol, preserve_topology=True)
    rings = [enc_coords(r.coords) for r in [p.exterior, *p.interiors]]
    rings = [r for r in rings if r and len(r) >= 6]
    return rings or None


def load(name):
    p = D / f"{name}.json"
    return json.loads(p.read_text())["elements"] if p.exists() and p.stat().st_size > 50 else []


def way_line(e):
    g = e.get("geometry")
    return LineString([(p["lon"], p["lat"]) for p in g]) if g and len(g) >= 2 else None


def area_geom(e):
    """Polygon for a closed way or a multipolygon relation (built from member geometry)."""
    if e["type"] == "way":
        g = e.get("geometry")
        if not g or len(g) < 4 or (g[0]["lat"], g[0]["lon"]) != (g[-1]["lat"], g[-1]["lon"]):
            return None
        p = Polygon([(q["lon"], q["lat"]) for q in g]).buffer(0)
        return p if not p.is_empty else None
    outer, inner = [], []
    for m in e.get("members", []):
        if m.get("type") != "way" or not m.get("geometry") or len(m["geometry"]) < 2:
            continue
        (inner if m.get("role") == "inner" else outer).append(LineString([(q["lon"], q["lat"]) for q in m["geometry"]]))
    if not outer:
        return None
    o = unary_union(list(polygonize(unary_union(outer))))
    if inner:
        o = o.difference(unary_union(list(polygonize(unary_union(inner)))))
    return o.buffer(0) if not o.is_empty else None


FRAME = box(W0, S0, E0, N0)
names, name_ix = [], {}


def nid(n):
    if not n:
        return -1
    if n not in name_ix:
        name_ix[n] = len(names)
        names.append(n)
    return name_ix[n]


# ---- land from coastline (land lies on the left of coastline ways)
coast = [e for e in load("coast") if e["type"] == "way" and e.get("tags", {}).get("natural") == "coastline"]
segs, seg_dir = [], []
for e in coast:
    l = way_line(e)
    if l is None:
        continue
    c = list(l.coords)
    for a, b in zip(c, c[1:]):
        segs.append(LineString([a, b]))
        seg_dir.append((a, b))
tree = STRtree(segs)
faces = list(polygonize(unary_union([way_line(e) for e in coast if way_line(e) is not None] + [FRAME.exterior])))
land = []
for f in faces:
    if f.area < 1e-9:
        continue
    p = f.representative_point()
    i = tree.nearest(p)
    (ax, ay), (bx, by) = seg_dir[i]
    if (bx - ax) * (p.y - ay) - (by - ay) * (p.x - ax) > 0:
        land.append(f)
land_u = unary_union(land)
LAND = [r for p in polys_of(land_u) for r in (enc_poly(p, 0.00003) or [])]
print("land faces", len(land), "rings", len(LAND))

# ---- areas
CAT = {}
for e in load("land"):
    t = e.get("tags", {})
    n = t.get("natural")
    lu, le, ae = t.get("landuse"), t.get("leisure"), t.get("aeroway")
    k = None
    if n == "wetland":
        k = "mangrove" if t.get("wetland") == "mangrove" else "wetland"
    elif n == "water":
        k = "water"
    elif n in ("wood", "scrub") or lu == "forest":
        k = "wood"
    elif n in ("beach", "sand"):
        k = "beach"
    elif n == "bare_rock":
        k = "rock"
    elif le in ("park", "garden") or lu in ("grass", "recreation_ground", "meadow"):
        k = "park"
    elif le in ("stadium", "pitch"):
        k = "sport"
    elif lu == "cemetery":
        k = "cemetery"
    elif lu in ("industrial", "port"):
        k = "industrial"
    elif ae in ("aerodrome", "apron"):
        k = "airport"
    if k is None:
        continue
    g = area_geom(e)
    if g is None:
        continue
    for p in polys_of(g.intersection(FRAME)):
        if p.area < 2e-9:
            continue
        r = enc_poly(p, 0.00003)
        if r:
            CAT.setdefault(k, []).append(r)

# ---- lines: waterways, rail, ferry, piers, runways
WL, RAIL, FERRY, PIER, RUNWAY = [], [], [], [], []
for e in load("land"):
    if e["type"] != "way":
        continue
    t = e.get("tags", {})
    l = way_line(e)
    if l is None:
        continue
    if t.get("waterway") in ("river", "stream", "canal", "drain"):
        a = enc_coords(l.simplify(0.00003).coords)
        if a:
            WL.append([nid(t.get("name")), a, 1 if t["waterway"] in ("river", "canal") else 0])
    elif t.get("railway") in ("rail", "narrow_gauge", "light_rail", "disused", "abandoned", "construction", "preserved"):
        a = enc_coords(l.simplify(0.00002).coords)
        if a:
            RAIL.append([0 if t["railway"] in ("rail", "narrow_gauge", "light_rail", "preserved") else 1, a])
    elif t.get("route") == "ferry":
        a = enc_coords(l.simplify(0.0001).coords)
        if a:
            FERRY.append([nid(t.get("name")), a])
    elif t.get("man_made") in ("pier", "breakwater", "groyne"):
        a = enc_coords(l.coords)
        if a:
            PIER.append(a)
    elif t.get("aeroway") in ("runway", "taxiway"):
        a = enc_coords(l.coords)
        if a:
            RUNWAY.append([1 if t["aeroway"] == "runway" else 0, a])

# ---- streets
CLS = {"motorway": "T", "trunk": "T", "primary": "P", "secondary": "S", "tertiary": "R", "unclassified": "L", "residential": "L",
       "living_street": "L", "road": "L", "service": "V", "track": "K", "pedestrian": "F", "footway": "F", "path": "F", "steps": "F",
       "cycleway": "F", "bridleway": "F"}
TOL = {"T": .00002, "P": .00002, "S": .00002, "R": .000025, "L": .00003, "V": .00003, "K": .00004, "F": .00003}
groups = collections.defaultdict(list)
for e in load("roads"):
    t = e.get("tags", {})
    c = CLS.get(t.get("highway", "").replace("_link", ""))
    if not c:
        continue
    l = way_line(e)
    if l is None:
        continue
    groups[(c, t.get("name") or t.get("ref") or "", "b" if t.get("bridge") in ("yes", "viaduct") else "")].append(l)
ROADS = collections.defaultdict(list)
for (c, n, br), ls in groups.items():
    for l in lines_of(linemerge(MultiLineString(ls))):
        a = enc_coords(l.simplify(TOL[c]).coords)
        if a:
            ROADS[c].append([nid(n), a] + ([1] if br else []))

# ---- communes and quartiers
admin = load("admin")
COMMUNES, QUARTIERS = [], []
cgeo = {}
for e in admin:
    t = e.get("tags", {})
    if e["type"] != "relation" or t.get("admin_level") not in ("8", "10"):
        continue
    g = area_geom(e)
    if g is None:
        continue
    lp = g.representative_point()
    x, y = u(lp.x, lp.y)
    rings = [r for p in polys_of(g) for r in (enc_poly(p, 0.00004) or [])]
    if t["admin_level"] == "8":
        cgeo[t["name"]] = g
        COMMUNES.append({"n": t["name"], "r": rings, "x": x, "y": y})
    else:
        QUARTIERS.append({"n": t["name"], "r": rings, "x": x, "y": y, "_g": g})
for q in QUARTIERS:
    rp = q.pop("_g").representative_point()
    q["c"] = next((n for n, g in cgeo.items() if g.contains(rp)), "")

ISLANDS = []
for e in load("coast"):
    t = e.get("tags", {})
    if t.get("place") in ("island", "islet") and t.get("name"):
        g = area_geom(e)
        if g is None:
            continue
        rp = g.representative_point()
        x, y = u(rp.x, rp.y)
        a_km2 = g.area * (111.32 * COSL) * 110.57
        ISLANDS.append({"n": t["name"], "x": x, "y": y, "k": 1 if t["place"] == "island" else 0, "a": round(a_km2, 2)})
PLACES = []
for e in admin:
    t = e.get("tags", {})
    if e["type"] == "node" and t.get("place") in ("suburb", "quarter", "neighbourhood", "village", "hamlet", "town", "islet") and t.get("name"):
        x, y = u(e["lon"], e["lat"])
        PLACES.append({"n": t["name"], "t": t["place"], "x": x, "y": y})

# ---- public places only (no hotels, shops, banks, restaurants, private clinics or companies)
PRIV = re.compile(r"(?i)clinique|h[oô]tel|sarl|\bs\.?a\.?\b|group|soci[ée]t[ée]|banque|bank|priv[ée]e?|polyclinique|cabinet|pharmacie|restaurant|supermarch|station[- ]service|total|shell")
POI = []
seen = set()
for e in load("poi"):
    t = e.get("tags", {})
    n = t.get("name:fr") or t.get("name")
    if t.get("operator:type") in ("private", "commercial", "business") or (n and PRIV.search(n)):
        continue
    a, tour, hi = t.get("amenity"), t.get("tourism"), t.get("historic")
    if a == "place_of_worship":
        k = "mosque" if t.get("religion") == "muslim" else "church" if t.get("religion") == "christian" else "worship"
    elif a == "hospital":
        k = "hospital"
    elif a in ("university", "college"):
        k = "univ"
    elif a == "marketplace":
        k = "market"
    elif a in ("townhall", "courthouse") or t.get("office") == "government":
        k = "gov"
    elif a in ("library", "theatre", "arts_centre", "community_centre") or tour == "museum":
        k = "culture"
    elif hi or tour in ("attraction", "artwork", "viewpoint") or t.get("man_made") == "lighthouse":
        k = "monument"
    elif t.get("leisure") == "stadium":
        k = "stadium"
    elif t.get("natural") == "beach":
        k = "beach"
    elif t.get("natural") in ("cape", "peak"):
        k = "cape"
    elif a == "ferry_terminal":
        k = "ferry"
    elif a == "bus_station" or t.get("railway") in ("station", "halt"):
        k = "station"
    elif t.get("aeroway") == "aerodrome":
        k = "airport"
    elif a in ("police", "fire_station"):
        k = "service"
    else:
        continue
    if not n and k not in ("beach",):
        continue
    lat = e.get("lat") or e.get("center", {}).get("lat")
    lon = e.get("lon") or e.get("center", {}).get("lon")
    if lat is None:
        continue
    x, y = u(lon, lat)
    key = (k, n, x // 50, y // 50)
    if key in seen:
        continue
    seen.add(key)
    POI.append({"t": k, "n": n or "Plage", "x": x, "y": y})

# ---- curation: public institutions only, clean names
KEEP = {
    "univ": r"Gamal Abdel Nasser|Lansana Cont|Lansana CONTE|RECTORAT UGANC|ISSEG|ISFAD|Faculté de Médecine|Ecole Normale Supérieure|École Nationale|ENAM$|Institut Supérieur Sage|Paramédical|^CFP |Centre de Formation Professionnelle|Bibliothèque universitaire|Institut National de Santé",
    "hospital": r"Donka|Ignace Deen|Sino|sino|^CMC|Centre Médical Communal|^CS_",
    "market": r"^Marché|^Petit Marché|Tabossy",
    "monument": r"Monument|Phare|Place des|Samory|Statue|Statut|Palais|Ancienne prison",
    "culture": r"Musée|Franco-Guinéen|Keita Fodeba|Maison des [jJ]eunes|[Bb]ibliothèque|Point de [lL]ecture",
    "gov": r"^(Ministère |Mairie|Commune|Cour |Direction|Bureau du|Gouvern|Institut|Etat civil|Cité Ministérielle|Agence|Académie|Comité|INS$|DCE|ANA|ARMP|Centre de gestion)",
    "ferry": r"^(Port|Débarquadère|Kassa|Soro|Teminataye|Conakry)",
    "station": r"^(?!Rue |Mz |Sig )",
}
RENAME = {"Donka Hospital": "Hôpital national Donka", "Hopital Ignace Deen": "Hôpital national Ignace Deen", "Hôpital Sinoguineen": "Hôpital sino-guinéen",
          "CS_Wanindara": "Centre de santé de Wanindara", "Statut des Antilopes": "Statue des Antilopes", "Conakry": "Port de Conakry",
          "Palais Roi Mohamed V": "Palais Mohammed-V", "RECTORAT UGANC": "Université Gamal Abdel Nasser (rectorat)", "Kassa": "Embarcadère de Kassa",
          "Soro": "Embarcadère de Soro", "Teminataye": "Embarcadère de Téminétaye", "Débarquadère de Kaporo": "Débarcadère de Kaporo",
          "Ministère": None, "Mosquée": None, "Eglise": None, "Église": None, "JW.ORG": None, "Bureaux": None, "Bald": None}
cur = []
for p in POI:
    pat = KEEP.get(p["t"])
    if pat and not re.search(pat, p["n"]):
        continue
    if p["n"] in RENAME:
        if RENAME[p["n"]] is None:
            continue
        p = {**p, "n": RENAME[p["n"]]}
    cur.append(p)
POI = cur
CKY5 = {"Kaloum", "Dixinn", "Matam", "Ratoma", "Matoto"}
COMMUNES = [{**c, "k": 1 if c["n"] in CKY5 else 0} for c in COMMUNES]
LOOS = {"Île Tamara", "Île Kassa", "Île Room", "Île Blanche", "Île de Corail", "Île Cabris", "Île Souride", "Îlot de la Bouteille"}
ISLANDS = [{**i, "l": 1 if i["n"] in LOOS else 0} for i in ISLANDS]

# initial view: the Conakry communes + Loos islands
ext = unary_union([g for n, g in cgeo.items() if n in CKY5] + [box(-13.87, 9.43, -13.70, 9.52)]).bounds
x0, y1 = u(ext[0], ext[1])
x1, y0 = u(ext[2], ext[3])
W, H = u(E0, S0)
CKY = {"W": W, "H": H, "unit": UNIT, "view": [x0, y0, x1 - x0, y1 - y0], "names": names, "land": LAND, "areas": CAT,
       "roads": ROADS, "water": WL, "rail": RAIL, "ferry": FERRY, "pier": PIER, "runway": RUNWAY,
       "communes": COMMUNES, "quartiers": QUARTIERS, "islands": ISLANDS, "places": PLACES, "poi": POI}
s = json.dumps(CKY, ensure_ascii=False, separators=(",", ":"))
(HERE / "cky.json").write_text(s, encoding="utf-8")
sz = lambda o: len(json.dumps(o, separators=(",", ":"), ensure_ascii=False)) // 1024
print("cky.json", len(s) // 1024, "KB", {k: sz(v) for k, v in CKY.items() if k not in ("W", "H", "unit", "view")})
print("roads", {k: len(v) for k, v in ROADS.items()}, "areas", {k: len(v) for k, v in CAT.items()})
print("communes", [c["n"] for c in COMMUNES], "quartiers", len(QUARTIERS), "islands", [(i["n"], i["a"]) for i in ISLANDS])
print("poi", collections.Counter(p["t"] for p in POI))
