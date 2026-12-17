"""Build compact map geometry (GEO) for the site: prefectures, regions, rivers, towns, peaks, sites."""
import json, math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).with_name("pylib")))
from shapely.geometry import shape, box, LineString, MultiLineString, Point, mapping
from shapely.ops import unary_union, linemerge

G = pathlib.Path(__file__).with_name("geo")
LON0, LON1, LAT0, LAT1 = -15.25, -7.45, 7.05, 12.85
K = 1000 / ((LON1 - LON0) * math.cos(math.radians(10)))
W = 1000
H = round((LAT1 - LAT0) * K)


def px(lon, lat):
    return ((lon - LON0) * math.cos(math.radians(10)) * K, (LAT1 - lat) * K)


def path(geom, tol):
    g = geom.simplify(tol, preserve_topology=True)
    polys = [g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))
    out = []
    for p in polys:
        if p.geom_type != "Polygon":
            continue
        for ring in [p.exterior, *p.interiors]:
            pts = [px(x, y) for x, y in ring.coords]
            if len(pts) < 4:
                continue
            out.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
    return "".join(out)


def lpath(geom, tol):
    g = geom.simplify(tol)
    lines = [g] if g.geom_type == "LineString" else list(getattr(g, "geoms", []))
    return "".join("M" + "L".join(f"{px(x, y)[0]:.1f} {px(x, y)[1]:.1f}" for x, y in l.coords) for l in lines if len(l.coords) > 1)


NAMES = {"Boke": "Boké", "Dubreka": "Dubréka", "Forecariah": "Forécariah", "Gueckedou": "Guéckédou", "Kerouane": "Kérouané",
         "Labe": "Labé", "Lelouma": "Lélouma", "Nzerekore": "N'Zérékoré", "Telimele": "Télimélé", "Tougue": "Tougué"}
REGION = {}
for r, ps in {"basse": "Boffa Boké Coyah Dubréka Forécariah Fria Kindia Conakry",
              "moyenne": "Dalaba Gaoual Koubia Koundara Labé Lélouma Mali Mamou Pita Télimélé Tougué",
              "haute": "Dabola Dinguiraye Faranah Kankan Kérouané Kouroussa Mandiana Siguiri",
              "forestiere": "Beyla Guéckédou Kissidougou Lola Macenta N'Zérékoré Yomou"}.items():
    for p in ps.split():
        REGION[p] = r

adm = json.load(open(G / "adm2.geojson"))
prefs, by_region = [], {}
for f in adm["features"]:
    n = NAMES.get(f["properties"]["shapeName"], f["properties"]["shapeName"])
    g = shape(f["geometry"]).buffer(0)
    by_region.setdefault(REGION[n], []).append(g)
    rp = g.representative_point()
    x0, y0, x1, y1 = g.bounds
    prefs.append({"n": n, "r": REGION[n], "d": path(g, 0.006), "lx": round(px(rp.x, rp.y)[0], 1), "ly": round(px(rp.x, rp.y)[1], 1),
                  "b": [round(v, 1) for v in (*px(x0, y1), *px(x1, y0))]})
country = unary_union([g for gs in by_region.values() for g in gs])
regions = {}
for r, gs in by_region.items():
    u = unary_union(gs).buffer(0.002).buffer(-0.002)
    x0, y0, x1, y1 = u.bounds
    regions[r] = {"d": path(u, 0.004), "b": [round(v, 1) for v in (*px(x0, y1), *px(x1, y0))]}

frame = box(LON0 - .3, LAT0 - .3, LON1 + .3, LAT1 + .3)
neigh = []
for f in json.load(open(G / "countries.geojson"))["features"]:
    iso = f["properties"].get("ADM0_A3")
    if iso not in ("GNB", "SEN", "MLI", "CIV", "LBR", "SLE"):
        continue
    g = shape(f["geometry"]).buffer(0).intersection(frame)
    if g.is_empty:
        continue
    vis = g.intersection(box(LON0, LAT0, LON1, LAT1))
    rp = vis.representative_point() if not vis.is_empty else g.representative_point()
    label = {"GNB": "GUINÉE-BISSAU", "SEN": "SÉNÉGAL", "MLI": "MALI", "CIV": "CÔTE D'IVOIRE", "LBR": "LIBERIA", "SLE": "SIERRA LEONE"}[iso]
    neigh.append({"n": label, "d": path(g, 0.01), "lx": round(px(rp.x, rp.y)[0], 1), "ly": round(px(rp.x, rp.y)[1], 1)})

# rivers (OSM) -- merge ways by name, keep the main named rivers
KEEP = {"Le Niger": ("Niger", 1), "Tinkisso": ("Tinkisso", 1), "Milo": ("Milo", 1), "Niandan": ("Niandan", 1), "Mafou": ("Mafou", 2),
        "Sankarani": ("Sankarani", 1), "Bafing": ("Bafing", 1), "Konkouré": ("Konkouré", 1), "Fatala": ("Fatala", 2), "Kogon": ("Kogon", 2),
        "Tominé": ("Tominé", 2), "Fié": ("Fié", 2), "Diani": ("Diani", 2), "Makona": ("Makona", 2), "Mongo": ("Mongo", 2), "Cavally": ("Cavally", 2),
        "Oulé": ("Oulé", 2), "Kokoulo": ("Kokoulo", 2), "Falémé": ("Falémé", 2), "Kakrima": ("Kakrima", 2), "Dion": ("Dion", 2), "Bakoyé": ("Bakoyé", 2),
        "Loffa": ("Lofa", 2), "Kolenté": ("Kolenté", 2), "Koliba": ("Koliba", 2), "Gambie": ("Gambie", 1)}
lines = {}
for w in json.load(open(G / "osm_rivers.json"))["elements"]:
    n = w["tags"].get("name")
    if n in KEEP and w.get("geometry"):
        lines.setdefault(KEEP[n], []).append(LineString([(p["lon"], p["lat"]) for p in w["geometry"]]))
for f in json.load(open(G / "rivers.geojson"))["features"]:
    n = f["properties"].get("name")
    if n in ("Gambia", "Gêba"):
        key = ("Gambie", 1) if n == "Gambia" else ("Koliba", 2)
        if key in lines and n == "Gêba":
            continue
        g = shape(f["geometry"]).intersection(country.buffer(0.02))
        if not g.is_empty:
            lines.setdefault(key, []).extend([g] if g.geom_type == "LineString" else list(g.geoms))
rivers = []
for (n, rank), ls in lines.items():
    m = linemerge(MultiLineString([l for l in ls if l.geom_type == "LineString"]))
    m = m.intersection(frame)
    longest = max([m] if m.geom_type == "LineString" else list(m.geoms), key=lambda l: l.length)
    a, b = longest.interpolate(0.48, normalized=True), longest.interpolate(0.52, normalized=True)
    (ax, ay), (bx, by) = px(a.x, a.y), px(b.x, b.y)
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    mid = longest.interpolate(0.5, normalized=True)
    rivers.append({"n": n, "k": rank, "d": lpath(m, 0.004), "lx": round(px(mid.x, mid.y)[0], 1), "ly": round(px(mid.x, mid.y)[1], 1), "a": round(ang)})

# towns: prefecture seats
osm = json.load(open(G / "osm_places.json"))["elements"]
loc = {}
for e in osm:
    n = e["tags"].get("name")
    if n and e["tags"].get("place") in ("city", "town"):
        loc.setdefault(n, (e["lon"], e["lat"]))
loc["N'Zérékoré"] = loc.get("N'Zérékoré")
towns = []
for p in prefs:
    c = loc.get(p["n"])
    if c is None:
        print("no town", p["n"])
        continue
    x, y = px(*c)
    towns.append({"n": p["n"], "x": round(x, 1), "y": round(y, 1), "cap": p["n"] == "Conakry"})

PEAKS = [("Mont Nimba", 1752, -8.414, 7.62), ("Mont Loura", 1515, -12.259, 12.112), ("Pic de Tibé", 1504, -8.886, 8.862),
         ("Mont Bala", 1387, -9.413, 8.178), ("Mont Tinka", 1372, -12.252, 10.716), ("Mont Gangan", 1115, -12.9, 10.073), ("Mont Badiar", 505, -13.389, 12.464)]
peaks = [{"n": n, "alt": a, "x": round(px(lo, la)[0], 1), "y": round(px(lo, la)[1], 1)} for n, a, lo, la in PEAKS]

# sites placed precisely (village / summit coordinates from OpenStreetMap & Natural Earth)
SITES = [("Ancien port fruitier et esclaveries de Benty", -13.218, 9.163), ("Village historique de Timbo", -11.828, 10.634),
         ("Chute de Ditinn", -12.177, 10.883), ("Falaises de Doucki", -12.599, 10.985), ("Case d'Alpha Yaya Diallo à Foulamory", -13.84, 12.16),
         ("Sources thermales de Koffara à Foulamory", -13.82, 12.14), ("Grotte de Djindjimma à Yèmbèrin", -12.349, 11.816),
         ("La Dame de Mali (mont Loura)", -12.259, 12.112), ("Mont Souti à Souguéta", -12.537, 10.15),
         ("Chute de « Quinze » près du camp Kémé Bourama et du mont Gangan", -12.9, 10.073), ("Mont Badiar", -13.389, 12.464),
         ("Source du fleuve Niger à Kobikoro", -10.544, 9.213), ("Le Sosso Bala", -9.12, 12.312),
         ("Niani, ancienne capitale du prestigieux Empire du Mali", -8.385, 11.378), ("Cimetière des Blancs à Bissandougou", -9.151, 9.937),
         ("Grottes et chutes de Yombirô", -10.306, 9.088), ("Village de Sérédou", -9.283, 8.374), ("Plage de Koulé", -8.958, 7.776),
         ("Jardin primatologique des chimpanzés", -8.506, 7.651), ("Réserve du mont Nimba (crapauds vivipares, chimpanzés de Bossou), patrimoine mondial de l'UNESCO", -8.414, 7.62),
         ("Mare de Baro", -9.704, 10.608), ("Grande mosquée d'El Hadj Oumar Tall", -10.715, 11.296), ("Plages du Milo", -9.307, 10.384)]
sites = [{"s": s, "x": round(px(lo, la)[0], 1), "y": round(px(lo, la)[1], 1)} for s, lo, la in SITES]

km = round(100 * K / 111.32 / math.cos(math.radians(0)) * 1, 1)  # 100 km along a meridian, in px
GEO = {"W": W, "H": H, "km100": round(100 / 111.32 * K, 1), "border": path(country, 0.004), "regions": regions, "prefs": prefs,
       "neigh": neigh, "rivers": rivers, "towns": towns, "peaks": peaks, "sites": sites}
out = json.dumps(GEO, ensure_ascii=False, separators=(",", ":"))
pathlib.Path(__file__).with_name("geo.json").write_text(out, encoding="utf-8")
print("GEO", len(out) // 1024, "KB", "W", W, "H", H, "rivers", len(rivers), "towns", len(towns), "sites", len(sites))

# ---------------------------------------------------------------- v3b: sub-prefectures, villages, hamlets
import unicodedata
from shapely.prepared import prep


def plain(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn").replace("'", "").replace("-", " ").replace("’", "")


pref_shapes = [(p_n, prep(g), g) for p_n, g in ((NAMES.get(f["properties"]["shapeName"], f["properties"]["shapeName"]), shape(f["geometry"]).buffer(0)) for f in adm["features"])]


def pref_of(pt):
    for n, pg, g in pref_shapes:
        if pg.contains(pt):
            return n
    best = min(pref_shapes, key=lambda t: t[2].distance(pt))
    return best[0] if best[2].distance(pt) < 0.05 else None


vil = json.load(open(G / "osm_villages.json"))["elements"]
KIND = {"town": 0, "village": 1, "hamlet": 2, "isolated_dwelling": 2, "locality": 2}
places, accent = {"basse": [], "moyenne": [], "haute": [], "forestiere": []}, {}
for e in vil:
    n = e["tags"].get("name:fr") or e["tags"]["name"]
    if any("߀" <= ch <= "߿" for ch in n):  # N'Ko-only names: keep latin part if any
        n = "".join(ch for ch in n if not ("߀" <= ch <= "߿")).strip()
        if not n:
            continue
    pt = Point(e["lon"], e["lat"])
    pn = pref_of(pt)
    if pn is None:
        continue
    x, y = px(e["lon"], e["lat"])
    places[REGION[pn]].append([round(x, 1), round(y, 1), n, KIND[e["tags"]["place"]]])
    if KIND[e["tags"]["place"]] <= 1:
        accent.setdefault(plain(n), n)

adm3 = json.load(open(G / "adm3.geojson"))
subs = []
for f in adm3["features"]:
    g = shape(f["geometry"]).buffer(0)
    raw = f["properties"]["shapeName"]
    centre = raw.endswith(" Ctre") or raw.endswith(" Centre")
    base = raw.replace(" Ctre", "").replace(" Centre", "").strip()
    nice = accent.get(plain(base), base)
    rp = g.representative_point()
    pn = pref_of(rp)
    if pn is None:
        continue
    subs.append({"n": nice + (" (centre)" if centre else ""), "p": pn, "r": REGION[pn], "d": path(g, 0.0025),
                 "lx": round(px(rp.x, rp.y)[0], 1), "ly": round(px(rp.x, rp.y)[1], 1)})
GEO["subs"] = subs
GEO["places"] = places
out = json.dumps(GEO, ensure_ascii=False, separators=(",", ":"))
pathlib.Path(__file__).with_name("geo.json").write_text(out, encoding="utf-8")
print("GEO v3b", len(out) // 1024, "KB", "subs", len(subs), {k: len(v) for k, v in places.items()})
