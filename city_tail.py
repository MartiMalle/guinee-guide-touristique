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
for pts in order:
    varint(len(pts), buf)
    x0, y0 = pts[0]
    varint(zz(x0 - px_), buf)
    varint(zz(y0 - py_), buf)
    px_, py_ = x0, y0
    lx, ly = x0, y0
    for x, y in pts[1:]:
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
print(KEY, len(s) // 1024, "KB json,", len(buf) // 1024, "KB buildings,", len(order), "buildings", {k: sz(v) for k, v in CKY.items() if k in ("land", "areas", "roads", "quartiers", "poi", "names")})
print(" roads", {k: len(v) for k, v in ROADS.items()}, "areas", {k: len(v) for k, v in CAT.items()})
print(" communes", [c["n"] for c in COMMUNES][:20], "quartiers", len(QUARTIERS), "places", len(PLACES))
print(" poi", dict(collections.Counter(p["t"] for p in POI)))
