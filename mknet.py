"""Add the transport network (roads by class and surface, tracks, paths, railways, ferries, airports, ports, stations) to geo.json."""
import json, math, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).with_name("pylib")))
from shapely.geometry import LineString, MultiLineString, shape, Point
from shapely.ops import linemerge, unary_union
from shapely.prepared import prep

HERE = pathlib.Path(__file__).parent
NET = HERE / "geo" / "net"
GEO = json.loads((HERE / "geo.json").read_text())
LON0, LAT1 = -15.25, 12.85
K = 1000 / ((-7.45 - LON0) * math.cos(math.radians(10)))
COS = math.cos(math.radians(10))


def px(lon, lat):
    return ((lon - LON0) * COS * K, (LAT1 - lat) * K)


def num(v):
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s.replace("0.", ".", 1) if s.startswith("0.") else s.replace("-0.", "-.", 1)


def join(nums):
    out = ""
    for n in nums:
        out += n if (not out or n.startswith("-") or (n.startswith(".") and "." in out.split(" ")[-1].split("-")[-1] and not out.endswith(" "))) else " " + n
    return out


def enc(geom, tol):
    """Compact SVG path: absolute move, then relative lines at 0.1 px precision."""
    if geom.is_empty:
        return ""
    g = geom.simplify(tol)
    parts = [g] if g.geom_type == "LineString" else [x for x in getattr(g, "geoms", []) if x.geom_type == "LineString"]
    out = []
    for l in parts:
        pts = [px(x, y) for x, y in l.coords]
        q = [(round(x * 10), round(y * 10)) for x, y in pts]
        seq, last = [], None
        for c in q:
            if c != last:
                seq.append(c)
                last = c
        if len(seq) < 2:
            continue
        d = "M" + join([num(seq[0][0] / 10), num(seq[0][1] / 10)]) + "l"
        nums = []
        for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
            nums += [num((x1 - x0) / 10), num((y1 - y0) / 10)]
        out.append(d + join(nums))
    return "".join(out)


PAVED = {"paved", "asphalt", "concrete", "chipseal", "sett", "paving_stones", "cobblestone", "concrete:plates", "metal", "concrete:lanes"}
UNPAVED = {"unpaved", "ground", "dirt", "gravel", "compacted", "sand", "earth", "laterite", "fine_gravel", "mud", "grass", "rock", "pebblestone", "clay", "dirt/sand", "soil"}
CLS = {"motorway": "T", "trunk": "T", "primary": "P", "secondary": "S", "tertiary": "R", "unclassified": "U", "track": "K",
       "path": "F", "footway": "F", "bridleway": "F"}
NATREF = re.compile(r"^\s*R?N\s?-?\s?(\d+)", re.I)


def surf(tags):
    s = (tags.get("surface") or "").lower()
    if s in PAVED:
        return "p"
    if s in UNPAVED:
        return "u"
    return "x"


def load(name):
    p = NET / f"{name}.json"
    if not p.exists() or p.stat().st_size < 50:
        return []
    try:
        return json.loads(p.read_text())["elements"]
    except (ValueError, KeyError) as err:
        print(f"skipped {name}: {err}")
        return []


# region polygons (from prefecture shapes) for clipping
adm = json.loads((HERE / "geo" / "adm2.geojson").read_text())
NAMES = {"Boke": "Boké", "Dubreka": "Dubréka", "Forecariah": "Forécariah", "Gueckedou": "Guéckédou", "Kerouane": "Kérouané",
         "Labe": "Labé", "Lelouma": "Lélouma", "Nzerekore": "N'Zérékoré", "Telimele": "Télimélé", "Tougue": "Tougué"}
pref_region = {p["n"]: p["r"] for p in GEO["prefs"]}
reg_geom = {}
for f in adm["features"]:
    n = NAMES.get(f["properties"]["shapeName"], f["properties"]["shapeName"])
    reg_geom.setdefault(pref_region[n], []).append(shape(f["geometry"]).buffer(0))
reg_geom = {r: unary_union(g) for r, g in reg_geom.items()}
reg_clip = {r: g.buffer(0.06) for r, g in reg_geom.items()}
country = unary_union(list(reg_geom.values()))

MINLEN = {"K": 0.006, "F": 0.010}  # drop tiny fragments (degrees, ~450 / 650 m)
groups, refs = {}, {}


def elements():
    for name in ("major", "unc", "trk1", "trk2", "trk3", "path"):
        for e in load(name):
            yield e


for e in elements():
    t = e.get("tags", {})
    hw = t.get("highway", "").replace("_link", "")
    c = CLS.get(hw)
    if not c or not e.get("geometry") or len(e["geometry"]) < 2:
        continue
    if hw == "footway":
        continue
    if c in MINLEN:
        g0 = e["geometry"]
        if sum(abs(a["lat"] - b["lat"]) + abs(a["lon"] - b["lon"]) for a, b in zip(g0, g0[1:])) < MINLEN[c]:
            continue
    m = NATREF.match(t.get("ref", "") or "")
    nat = bool(m) and c in "TPSRU"
    key = ("N" if nat else c) + surf(t)
    line = LineString([(p["lon"], p["lat"]) for p in e["geometry"]])
    groups.setdefault(key, []).append(line)
    if nat:
        refs.setdefault("N" + m.group(1), []).append(line)

TOL = {"N": .0025, "T": .0025, "P": .0025, "S": .002, "R": .0015, "U": .0015, "K": .0018, "F": .002}
NATIONAL = ("N", "T", "P", "S")
merged = {k: linemerge(MultiLineString(v)) for k, v in groups.items()}
net = {"nat": {}, "reg": {r: {} for r in reg_geom}, "refs": [], "rail": [], "ferry": "", "poi": []}
for k, g in merged.items():
    if k[0] in NATIONAL:
        net["nat"][k] = enc(g, TOL[k[0]] * 1.6)
    for r, clip in reg_clip.items():
        net["reg"][r][k] = enc(g.intersection(clip), TOL[k[0]])


def label_at(geom, inside=None):
    if inside is not None:
        geom = geom.intersection(inside)
    if geom.is_empty:
        return None
    parts = [geom] if geom.geom_type == "LineString" else [x for x in getattr(geom, "geoms", []) if x.geom_type == "LineString"]
    if not parts:
        return None
    l = max(parts, key=lambda x: x.length)
    if l.length < 0.15:
        return None
    m = l.interpolate(0.5, normalized=True)
    x, y = px(m.x, m.y)
    return [round(x, 1), round(y, 1)]


for ref, lines in sorted(refs.items(), key=lambda kv: int(kv[0][1:])):
    g = linemerge(MultiLineString(lines))
    nat_pt = label_at(g)
    per_reg = {r: label_at(g, reg_geom[r]) for r in reg_geom}
    net["refs"].append({"n": ref, "p": nat_pt, "r": {r: p for r, p in per_reg.items() if p}})

# railways and ferries
RSTAT = {"rail": "a", "narrow_gauge": "a", "light_rail": "a", "preserved": "a", "disused": "d", "abandoned": "d", "construction": "c"}
rails = {}
for e in load("rail"):
    t = e.get("tags", {})
    if not e.get("geometry"):
        continue
    line = LineString([(p["lon"], p["lat"]) for p in e["geometry"]])
    if t.get("route") == "ferry":
        rails.setdefault("ferry", []).append(line)
        continue
    st = RSTAT.get(t.get("railway"))
    if st and (t.get("usage") != "industrial" or st == "a"):
        rails.setdefault(st + ("i" if t.get("usage") == "industrial" else ""), []).append(line)
for k, v in rails.items():
    d = enc(linemerge(MultiLineString(v)), .0012)
    if k == "ferry":
        net["ferry"] = d
    else:
        net["rail"].append({"k": k, "d": d})

# airports, ports, stations
seen = set()
for e in load("poi"):
    t = e.get("tags", {})
    lat, lon = (e.get("lat"), e.get("lon")) if "lat" in e else (e.get("center", {}).get("lat"), e.get("center", {}).get("lon"))
    if lat is None or not country.buffer(0.05).contains(Point(lon, lat)):
        continue
    if t.get("aeroway") in ("aerodrome", "airstrip"):
        kind = "air" if (t.get("aerodrome") == "international" or t.get("aerodrome:type") == "international" or "international" in (t.get("name", "").lower())) else "strip"
    elif t.get("railway") in ("station", "halt"):
        kind = "sta"
    elif t.get("harbour") or t.get("landuse") == "port":
        kind = "port"
    elif t.get("amenity") == "ferry_terminal":
        kind = "fer"
    else:
        continue
    name = t.get("name:fr") or t.get("name") or ""
    if re.search(r"(?i)rio tinto|djoliba|minier|cbg|smb|gac|bauxite|alumin", name):
        continue  # private/company facilities are left off the map
    name = {"Macenta Airport": "Aéroport de Macenta", "Conakry": "Port de Conakry", "Débarcadère": ""}.get(name, name)
    x, y = px(lon, lat)
    k2 = (kind, round(x), round(y))
    if k2 in seen:
        continue
    seen.add(k2)
    reg = next((r for r, g in reg_geom.items() if g.buffer(0.03).contains(Point(lon, lat))), None)
    net["poi"].append({"t": kind, "n": name, "x": round(x, 1), "y": round(y, 1), "r": reg})

GEO["net"] = net
s = json.dumps(GEO, ensure_ascii=False, separators=(",", ":"))
(HERE / "geo.json").write_text(s, encoding="utf-8")
size = lambda o: len(json.dumps(o, ensure_ascii=False)) // 1024
print("geo.json", len(s) // 1024, "KB | nat", size(net["nat"]), "KB | reg", {r: size(v) for r, v in net["reg"].items()},
      "| rail", [(r["k"], len(r["d"])) for r in net["rail"]], "| ferry", len(net["ferry"]), "| refs", len(net["refs"]),
      "| poi", {k: sum(1 for p in net["poi"] if p["t"] == k) for k in ("air", "strip", "sta", "port", "fer")},
      "| groups", {k: len(v) for k, v in groups.items()})
