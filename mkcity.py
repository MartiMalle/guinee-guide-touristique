"""Build city/<key>.json (+ .bld building footprints): detailed street maps of Grand Conakry and the regional capitals.
Usage: python3 mkcity.py <key>   (conakry, kindia, boke, mamou, labe, faranah, kankan, nzerekore)"""
import json, math, re, sys, pathlib, collections, glob
sys.path.insert(0, str(pathlib.Path(__file__).with_name("pylib")))
from shapely.geometry import LineString, MultiLineString, Polygon, MultiPolygon, Point, box
from shapely.ops import linemerge, unary_union, polygonize
from shapely.strtree import STRtree

HERE = pathlib.Path(__file__).parent
CITIES = {
    "conakry": {"dirs": ["geo/cky", "geo/ckyx", "geo/ckyc"], "frame": (-13.90, 9.36, -13.25, 9.92), "view": (-13.87, 9.43, -13.33, 9.84), "bld": "geo/bld/cky_*.json"},
    "kindia": {"dirs": ["geo/city/kindia"], "frame": (-12.94, 9.99, -12.79, 10.12), "view": (-12.90, 10.01, -12.82, 10.09)},
    "boke": {"dirs": ["geo/city/boke"], "frame": (-14.37, 10.88, -14.23, 11.00), "view": (-14.33, 10.91, -14.26, 10.97)},
    "mamou": {"dirs": ["geo/city/mamou"], "frame": (-12.16, 10.32, -12.03, 10.43), "view": (-12.12, 10.35, -12.06, 10.40)},
    "labe": {"dirs": ["geo/city/labe"], "frame": (-12.36, 11.25, -12.21, 11.38), "view": (-12.32, 11.28, -12.25, 11.35)},
    "faranah": {"dirs": ["geo/city/faranah"], "frame": (-10.81, 9.98, -10.68, 10.10), "view": (-10.78, 10.01, -10.71, 10.07)},
    "kankan": {"dirs": ["geo/city/kankan"], "frame": (-9.38, 10.32, -9.23, 10.46), "view": (-9.34, 10.35, -9.27, 10.42)},
    "nzerekore": {"dirs": ["geo/city/nzerekore"], "frame": (-8.89, 7.69, -8.75, 7.82), "view": (-8.86, 7.72, -8.78, 7.79)},
    "dalaba": {"dirs": ["geo/city/dalaba"], "frame": (-12.317, 10.636, -12.187, 10.746), "view": (-12.287, 10.661, -12.217, 10.721), "bld": "geo/bld/dalaba.json"},
    "pita": {"dirs": ["geo/city/pita"], "frame": (-12.460, 11.002, -12.330, 11.111), "view": (-12.430, 11.027, -12.360, 11.086), "bld": "geo/bld/pita.json"},
    "siguiri": {"dirs": ["geo/city/siguiri"], "frame": (-9.240, 11.364, -9.110, 11.474), "view": (-9.210, 11.389, -9.140, 11.449), "bld": "geo/bld/siguiri.json"},
    "macenta": {"dirs": ["geo/city/macenta"], "frame": (-9.533, 8.491, -9.403, 8.601), "view": (-9.503, 8.516, -9.433, 8.576), "bld": "geo/bld/macenta.json"},
    "beyla": {"dirs": ["geo/city/beyla"], "frame": (-8.713, 8.635, -8.583, 8.745), "view": (-8.683, 8.660, -8.613, 8.720), "bld": "geo/bld/beyla.json"},
    "kissidougou": {"dirs": ["geo/city/kissidougou"], "frame": (-10.163, 9.137, -10.033, 9.247), "view": (-10.133, 9.162, -10.063, 9.222), "bld": "geo/bld/kissidougou.json"},
    "gueckedou": {"dirs": ["geo/city/gueckedou"], "frame": (-10.198, 8.507, -10.068, 8.617), "view": (-10.168, 8.532, -10.098, 8.592), "bld": "geo/bld/gueckedou.json"},
    "dabola": {"dirs": ["geo/city/dabola"], "frame": (-11.171, 10.687, -11.042, 10.797), "view": (-11.142, 10.712, -11.072, 10.772), "bld": "geo/bld/dabola.json"},
    "kouroussa": {"dirs": ["geo/city/kouroussa"], "frame": (-9.946, 10.596, -9.816, 10.706), "view": (-9.916, 10.621, -9.846, 10.681), "bld": "geo/bld/kouroussa.json"},
    "kamsar": {"dirs": ["geo/city/kamsar"], "frame": (-14.648, 10.609, -14.518, 10.719), "view": (-14.618, 10.634, -14.548, 10.694), "bld": "geo/bld/kamsar.json"},
    "fria": {"dirs": ["geo/city/fria"], "frame": (-13.646, 10.308, -13.516, 10.418), "view": (-13.616, 10.333, -13.546, 10.393), "bld": "geo/bld/fria.json"},
    "telimele": {"dirs": ["geo/city/telimele"], "frame": (-13.098, 10.847, -12.968, 10.957), "view": (-13.068, 10.872, -12.998, 10.932), "bld": "geo/bld/telimele.json"},
}
KEY = sys.argv[1]
CFG = CITIES[KEY]
CFG.setdefault("bld", f"geo/bld/{KEY}.json")
W0, S0, E0, N0 = CFG["frame"]
COSL = math.cos(math.radians((S0 + N0) / 2))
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


def load(*names):
    """Elements of every data dir for these file names, de-duplicated by OSM type and id."""
    out, seen = [], set()
    for d in CFG["dirs"]:
        for p in [q for name in names for q in [HERE / d / f"{name}.json", *sorted((HERE / d).glob(f"{name}_*.json"))]]:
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
    return out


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
land = []
if segs:
    tree = STRtree(segs)
    faces = list(polygonize(unary_union([way_line(e) for e in coast if way_line(e) is not None] + [FRAME.exterior])))
    for f in faces:
        if f.area < 1e-9:
            continue
        p = f.representative_point()
        i = tree.nearest(p)
        (ax, ay), (bx, by) = seg_dir[i]
        if (bx - ax) * (p.y - ay) - (by - ay) * (p.x - ax) > 0:
            land.append(f)
land_u = unary_union(land) if coast else FRAME
LAND = [r for p in polys_of(land_u) for r in (enc_poly(p, 0.00003) or [])]
print("land faces", len(land), "rings", len(LAND))

# ---- areas
CAT = {}
for e in load("land", "land2"):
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
PAVED = {"asphalt", "paved", "concrete", "concrete:plates", "paving_stones", "sett", "chipseal", "concrete:lanes"}
UNPAVED = {"unpaved", "dirt", "earth", "ground", "gravel", "fine_gravel", "compacted", "sand", "mud", "laterite", "grass", "rock", "pebblestone"}
groups = collections.defaultdict(list)
for e in load("roads"):
    t = e.get("tags", {})
    c = CLS.get(t.get("highway", "").replace("_link", ""))
    if not c:
        continue
    l = way_line(e)
    if l is None:
        continue
    sf = t.get("surface", "")
    sfc = 2 if sf in PAVED else 4 if sf in UNPAVED else 0
    if c == "K" and sfc == 0:
        sfc = 4
    groups[(c, t.get("name") or t.get("ref") or "", (1 if t.get("bridge") in ("yes", "viaduct") else 0) | sfc)].append(l)
ROADS = collections.defaultdict(list)
for (c, n, fl), ls in groups.items():
    for l in lines_of(linemerge(MultiLineString(ls)).intersection(FRAME)):
        a = enc_coords(l.simplify(TOL[c]).coords)
        if a:
            ROADS[c].append([nid(n), a] + ([fl] if fl else []))

# ---- communes and quartiers
admin = load("admin")
COMMUNES, QUARTIERS = [], []
cgeo = {}
for e in admin:
    t = e.get("tags", {})
    if e["type"] != "relation" or t.get("admin_level") not in ("8", "10") or not t.get("name"):
        continue
    g = area_geom(e)
    if g is None:
        continue
    g = g.intersection(FRAME)
    if g.is_empty or g.area < 1e-7:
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
    if e["type"] == "node" and t.get("place") in ("suburb", "quarter", "neighbourhood", "village", "hamlet", "town", "city", "islet") and t.get("name") and S0 <= e["lat"] <= N0 and W0 <= e["lon"] <= E0:
        x, y = u(e["lon"], e["lat"])
        PLACES.append({"n": t["name"], "t": t["place"], "x": x, "y": y})

# ---- landmarks. Named private entities are left out, except hotels and pharmacies (neutral directory);
# fuel stations are shown without their brand.
PRIV = re.compile(r"(?i)clinique|\bsarl\b|\bs\.?a\.?\b|\bsas\b|\bgroup\b|soci[ée]t[ée]|banque|\bbank\b|priv[ée]e?\b|polyclinique|cabinet|restaurant|supermarch|"
                  r"station[- ]service|\btotal\b|\bshell\b|\borange\b|\bmtn\b|cellcom|ecobank|\bvista\b|\buba\b|afriland|boutique|alimentation|quincaillerie|"
                  r"complexe scolaire|groupe scolaire|\bG\.?S\.?\b|[ée]cole internationale|institut priv|universit[ée] priv")
PUBLIC_HEALTH = re.compile(r"(?i)h[oô]pital|donka|ignace|sino|^cmc|centre m[ée]dical communal|centre de sant[ée]|^cs[_ ]|\bcsu\b|poste de sant[ée]|maternit[ée]|dispensaire")
POI = []
seen = set()


def poi_kind(t, n):
    a, tour, hi, hc = t.get("amenity"), t.get("tourism"), t.get("historic"), t.get("healthcare")
    if tour in ("hotel", "guest_house"):
        return "hotel"
    if a == "pharmacy" or hc == "pharmacy":
        return "pharmacy"
    if a == "fuel":
        return "fuel"
    if a in ("bank",) or t.get("operator:type") in ("private", "commercial", "business"):
        return None
    if n and PRIV.search(n):
        return None
    if a == "place_of_worship":
        return "mosque" if t.get("religion") == "muslim" else "church" if t.get("religion") == "christian" else "worship"
    if a == "hospital":
        return "hospital"
    if a in ("clinic", "doctors") or hc in ("centre", "clinic", "hospital"):
        return ("hospital" if n and re.search(r"(?i)h[oô]pital", n) else "health") if n and PUBLIC_HEALTH.search(n) else None
    if a in ("university", "college"):
        return "univ"
    if a == "school":
        return "school" if n and re.search(r"(?i)\b([ée]cole|coll[èe]ge|lyc[ée]e|EP|CEG|ENI|ENAM|[ée]cole normale)\b", n) else None
    if a == "marketplace":
        return "market"
    if a in ("townhall", "courthouse") or t.get("office") == "government":
        return "gov"
    if a in ("library", "theatre", "arts_centre", "community_centre", "cinema") or tour == "museum":
        return "culture"
    if hi or tour in ("attraction", "artwork", "viewpoint") or t.get("man_made") == "lighthouse":
        return "monument"
    if t.get("leisure") == "stadium":
        return "stadium"
    if t.get("leisure") == "park":
        return "park"
    if t.get("natural") == "beach":
        return "beach"
    if t.get("natural") == "cape":
        return "cape"
    if t.get("natural") == "peak":
        return "peak"
    if t.get("natural") == "waterfall" or t.get("waterway") == "waterfall":
        return "waterfall"
    if t.get("natural") == "cave_entrance":
        return "monument"
    if a == "ferry_terminal":
        return "ferry"
    if a in ("bus_station", "taxi") or t.get("railway") in ("station", "halt"):
        return "station"
    if t.get("aeroway") == "aerodrome":
        return "airport"
    if a in ("police", "fire_station"):
        return "service"
    if a == "post_office":
        return "post"
    if t.get("junction") or t.get("highway") in ("traffic_signals", "mini_roundabout"):
        return "junction"
    if t.get("place") == "square":
        return "square"
    if t.get("bridge") or t.get("man_made") == "bridge":
        return "bridge"
    if t.get("man_made") == "water_tower":
        return "landmark"
    return None


GENERIC = {"hotel": "Hôtel", "pharmacy": "Pharmacie", "fuel": "Station-service", "beach": "Plage", "waterfall": "Chute", "market": "Marché"}
for e in load("poi", "poi2"):
    t = e.get("tags", {})
    n = (t.get("name:fr") or t.get("name") or "").strip()
    k = poi_kind(t, n)
    if not k:
        continue
    if k == "fuel":
        n = ""
    if not n and k not in GENERIC:
        continue
    lat = e.get("lat") or e.get("center", {}).get("lat")
    lon = e.get("lon") or e.get("center", {}).get("lon")
    if lat is None or not (S0 <= lat <= N0 and W0 <= lon <= E0):
        continue
    x, y = u(lon, lat)
    key = (k, n, x // 40, y // 40)
    if key in seen:
        continue
    seen.add(key)
    POI.append({"t": k, "n": n or GENERIC[k], "x": x, "y": y})

# ---- curation of Conakry's legacy categories (public institutions only, clean names)
KEEP = {
    "univ": r"Gamal Abdel Nasser|Lansana Cont|Lansana CONTE|RECTORAT UGANC|ISSEG|ISFAD|Faculté de Médecine|Ecole Normale Supérieure|École Nationale|ENAM$|Institut Supérieur|Paramédical|^CFP |Centre de Formation Professionnelle|Bibliothèque universitaire|Institut National|Université|Universite",
    "gov": r"^(Ministère |Mairie|Commune|Cour |Tribunal|Direction|Bureau du|Gouvern|Préfecture|Prefecture|Sous-préfecture|Institut|Etat civil|Cité Ministérielle|Agence|Académie|Comité|INS$|DCE|ANA|ARMP|Centre de gestion|Assemblée|Palais)",
    "ferry": r"^(Port|Débarquadère|Débarcadère|Embarcadère|Kassa|Soro|Teminataye|Conakry)",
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
CKY5 = {"Kaloum", "Dixinn", "Matam", "Ratoma", "Matoto"} if KEY == "conakry" else {c["n"] for c in COMMUNES}
COMMUNES = [{**c, "k": 1 if c["n"] in CKY5 else 0} for c in COMMUNES]
LOOS = {"Île Tamara", "Île Kassa", "Île Room", "Île Blanche", "Île de Corail", "Île Cabris", "Île Souride", "Îlot de la Bouteille"}
ISLANDS = [{**i, "l": 1 if i["n"] in LOOS else 0} for i in ISLANDS]


# ---- building footprints: zigzag varints, buildings sorted in bands, first vertex relative to previous building
def zz(v):
    return (v << 1) ^ (v >> 63)


def varint(v, out):
    while v >= 0x80:
        out.append((v & 0x7F) | 0x80)
        v >>= 7
    out.append(v)


blds = []
for f in sorted(glob.glob(str(HERE / CFG["bld"]))):
    try:
        els = json.loads(pathlib.Path(f).read_text())["elements"]
    except Exception:
        print("unreadable", f)
        continue
    for e in els:
        g = e.get("geometry")
        if not g or len(g) < 4:
            continue
        lon0, lat0 = g[0]["lon"], g[0]["lat"]
        if not (S0 <= lat0 <= N0 and W0 <= lon0 <= E0):
            continue
        p = Polygon([(q["lon"], q["lat"]) for q in g])
        if not p.is_valid:
            p = p.buffer(0)
            if p.geom_type != "Polygon":
                continue
        p = p.simplify(0.000006, preserve_topology=True)
        pts = []
        for lon, lat in list(p.exterior.coords)[:-1]:
            q = u(lon, lat)
            if not pts or q != pts[-1]:
                pts.append(q)
        if len(pts) >= 3 and pts[0] != pts[-1]:
            blds.append((e["id"], pts))
uniq = {i: pts for i, pts in blds}
order = sorted(uniq.values(), key=lambda pts: (pts[0][1] // 250, pts[0][0]))
buf = bytearray()
px_ = py_ = 0
PARA_TOL = 1  # units: a 4-vertex footprint whose 4th corner is v0 + v2 - v1 within this tolerance is sent as 3 vertices
npara = 0
for pts in order:
    para = len(pts) == 4 and abs(pts[3][0] - (pts[0][0] + pts[2][0] - pts[1][0])) <= PARA_TOL and abs(pts[3][1] - (pts[0][1] + pts[2][1] - pts[1][1])) <= PARA_TOL
    npara += para
    sent = pts[:3] if para else pts
    varint(len(pts) * 2 + (1 if para else 0), buf)
    x0, y0 = pts[0]
    varint(zz(x0 - px_), buf)
    varint(zz(y0 - py_), buf)
    px_, py_ = x0, y0
    lx, ly = x0, y0
    for x, y in sent[1:]:
        varint(zz(x - lx), buf)
        varint(zz(y - ly), buf)
        lx, ly = x, y
OUTD = HERE / "city"
OUTD.mkdir(exist_ok=True)
(OUTD / f"{KEY}.bld").write_bytes(bytes(buf))

vx0, vy1 = u(CFG["view"][0], CFG["view"][1])
vx1, vy0 = u(CFG["view"][2], CFG["view"][3])
W, H = u(E0, S0)
CKY = {"key": KEY, "W": W, "H": H, "unit": UNIT, "view": [vx0, vy0, vx1 - vx0, vy1 - vy0], "names": names, "land": LAND, "areas": CAT,
       "roads": ROADS, "water": WL, "rail": RAIL, "ferry": FERRY, "pier": PIER, "runway": RUNWAY,
       "communes": COMMUNES, "quartiers": QUARTIERS, "islands": ISLANDS, "places": PLACES, "poi": POI, "nbld": len(order)}
s = json.dumps(CKY, ensure_ascii=False, separators=(",", ":"))
(OUTD / f"{KEY}.json").write_text(s, encoding="utf-8")
sz = lambda o: len(json.dumps(o, separators=(",", ":"), ensure_ascii=False)) // 1024
print(KEY, len(s) // 1024, "KB json,", len(buf) // 1024, "KB buildings,", len(order), "buildings,", npara, "parallelograms", {k: sz(v) for k, v in CKY.items() if k in ("land", "areas", "roads", "quartiers", "poi", "names")})
print(" roads", {k: len(v) for k, v in ROADS.items()}, "areas", {k: len(v) for k, v in CAT.items()})
print(" communes", [c["n"] for c in COMMUNES][:20], "quartiers", len(QUARTIERS), "places", len(PLACES))
print(" poi", dict(collections.Counter(p["t"] for p in POI)))
