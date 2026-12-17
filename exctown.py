"""Cut the town extracts out of a Geofabrik .osm.pbf, in the same JSON shape as the Overpass queries of fetchtown1.sh.
Usage: python3 exctown.py guinea-latest.osm.pbf [town ...]
Writes geo/city/<town>/{roads,coast,admin,land,poi}.json and geo/bld/<town>.json (Overpass 'out geom' / 'out center' layout).
Used when the public Overpass servers are saturated."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).with_name("pylib")))
import osmium

HERE = pathlib.Path(__file__).parent
MARGIN_LAT, MARGIN_LON = 0.055, 0.065  # same half-size as the Overpass boxes in fetchtowns.sh
TOWNS = {"dalaba": (10.6912, -12.2516), "pita": (11.0565, -12.3950), "siguiri": (11.4195, -9.1752), "macenta": (8.5458, -9.4679),
         "beyla": (8.6898, -8.6483), "kissidougou": (9.1924, -10.0983), "gueckedou": (8.5616, -10.1328), "dabola": (10.7422, -11.1065),
         "kouroussa": (10.6514, -9.8810), "kamsar": (10.6644, -14.5833), "fria": (10.3630, -13.5812), "telimele": (10.9020, -13.0327)}


def rx(p):
    return re.compile(p)


# (file, element types, [(key, matcher)]) -- matcher: None = key present, str = exact value, regex = full match
SEL = [
    ("roads", "w", [("highway", None)]),
    ("coast", "w", [("natural", "coastline")]), ("coast", "w", [("place", rx(r"island|islet"))]),
    ("admin", "r", [("boundary", "administrative"), ("admin_level", rx(r"8|9|10|11"))]),
    ("admin", "n", [("place", rx(r"suburb|quarter|neighbourhood|village|hamlet|town|city|island|islet"))]),
    ("admin", "w", [("place", rx(r"suburb|quarter|neighbourhood"))]),
    ("land", "w", [("natural", rx(r"water|wetland|wood|beach|scrub|bare_rock|sand|grassland"))]),
    ("land", "r", [("natural", rx(r"water|wetland|wood"))]),
    ("land", "w", [("waterway", rx(r"river|stream|canal|drain|riverbank"))]), ("land", "r", [("waterway", "riverbank")]),
    ("land", "w", [("landuse", rx(r"forest|cemetery|grass|industrial|port|military|recreation_ground|farmland|meadow|residential|commercial|retail|orchard"))]),
    ("land", "w", [("leisure", rx(r"park|stadium|pitch|garden"))]), ("land", "w", [("aeroway", rx(r"aerodrome|runway|taxiway|apron"))]),
    ("land", "w", [("railway", None)]), ("land", "w", [("route", "ferry")]), ("land", "w", [("amenity", "marketplace")]),
    ("poi", "nwr", [("amenity", rx(r"hospital|clinic|doctors|pharmacy|university|college|school|place_of_worship|marketplace|townhall|courthouse|library|theatre|police|fire_station|ferry_terminal|bus_station|arts_centre|community_centre|fuel|post_office|taxi|bank|cinema"))]),
    ("poi", "nwr", [("healthcare", None)]), ("poi", "nwr", [("tourism", rx(r"museum|attraction|viewpoint|artwork|hotel|guest_house"))]),
    ("poi", "nwr", [("historic", None)]), ("poi", "nwr", [("leisure", rx(r"stadium|park"))]), ("poi", "nwr", [("natural", rx(r"peak|waterfall|cave_entrance"))]),
    ("poi", "nwr", [("waterway", "waterfall")]), ("poi", "nwr", [("office", "government")]), ("poi", "nwr", [("railway", rx(r"station|halt"))]),
    ("poi", "nwr", [("aeroway", "aerodrome")]), ("poi", "n", [("highway", rx(r"traffic_signals|mini_roundabout")), ("name", None)]),
    ("poi", "n", [("junction", None), ("name", None)]), ("poi", "w", [("junction", "roundabout")]), ("poi", "nwr", [("place", "square")]),
    ("poi", "nwr", [("man_made", rx(r"water_tower|tower|bridge")), ("name", None)]), ("poi", "w", [("bridge", None), ("name", None)]),
    ("bld", "w", [("building", None)]),
]


def match(tags, conds):
    for k, m in conds:
        v = tags.get(k)
        if v is None or (isinstance(m, str) and v != m) or (hasattr(m, "fullmatch") and not m.fullmatch(v)):
            return False
    return True


def files_for(kind, tags):
    return {f for f, types, conds in SEL if kind in types and match(tags, conds)}


def boxes(names):
    return {t: (TOWNS[t][0] - MARGIN_LAT, TOWNS[t][1] - MARGIN_LON, TOWNS[t][0] + MARGIN_LAT, TOWNS[t][1] + MARGIN_LON) for t in names}


def hits(B, s, w, n, e):
    return [t for t, (bs, bw, bn, be) in B.items() if not (n < bs or s > bn or e < bw or w > be)]


def bbox(pts):
    lats, lons = [p["lat"] for p in pts], [p["lon"] for p in pts]
    return min(lats), min(lons), max(lats), max(lons)


def main():
    pbf = sys.argv[1]
    B = boxes(sys.argv[2:] or list(TOWNS))
    out = {t: {f: [] for f in ("roads", "coast", "admin", "land", "poi", "bld")} for t in B}
    rels, want = [], set()
    for r in osmium.FileProcessor(pbf, osmium.osm.RELATION):
        tags = {t.k: t.v for t in r.tags}
        fs = files_for("r", tags)
        if fs:
            mem = [(m.type, m.ref, m.role) for m in r.members]
            rels.append((r.id, tags, fs, mem))
            want.update(ref for t, ref, _ in mem if t == "w")
    print(len(rels), "relations retenues,", len(want), "chemins membres")
    geom = {}
    for o in osmium.FileProcessor(pbf, osmium.osm.NODE | osmium.osm.WAY).with_locations():
        if o.is_node():
            tags = {t.k: t.v for t in o.tags}
            if not tags or not o.location.valid():
                continue
            fs = files_for("n", tags)
            if not fs:
                continue
            lat, lon = o.location.lat, o.location.lon
            for t in hits(B, lat, lon, lat, lon):
                for f in fs:
                    out[t][f].append({"type": "node", "id": o.id, "lat": lat, "lon": lon, "tags": tags})
            continue
        tags = {t.k: t.v for t in o.tags}
        fs = files_for("w", tags) if tags else set()
        if not fs and o.id not in want:
            continue
        try:
            pts = [{"lat": round(n.lat, 7), "lon": round(n.lon, 7)} for n in o.nodes]
        except osmium.InvalidLocationError:
            continue
        if len(pts) < 2:
            continue
        if o.id in want:
            geom[o.id] = pts
        if not fs:
            continue
        s, w, n, e = bbox(pts)
        ts = hits(B, s, w, n, e)
        if not ts:
            continue
        nodes = [nd.ref for nd in o.nodes]
        for t in ts:
            for f in fs:
                if f == "bld":
                    out[t][f].append({"type": "way", "id": o.id, "geometry": pts})
                elif f == "poi":
                    out[t][f].append({"type": "way", "id": o.id, "center": {"lat": (s + n) / 2, "lon": (w + e) / 2}, "tags": tags})
                else:
                    out[t][f].append({"type": "way", "id": o.id, "nodes": nodes, "geometry": pts, "tags": tags})
    for rid, tags, fs, mem in rels:
        members = [{"type": {"w": "way", "n": "node", "r": "relation"}[t], "ref": ref, "role": role, **({"geometry": geom[ref]} if t == "w" and ref in geom else {})}
                   for t, ref, role in mem]
        pts = [p for m in members for p in m.get("geometry", [])]
        if not pts:
            continue
        s, w, n, e = bbox(pts)
        for t in hits(B, s, w, n, e):
            for f in fs:
                el = {"type": "relation", "id": rid, "tags": tags}
                el.update({"center": {"lat": (s + n) / 2, "lon": (w + e) / 2}} if f == "poi" else {"members": members})
                out[t][f].append(el)
    for t, parts in out.items():
        d = HERE / "geo" / "city" / t
        d.mkdir(parents=True, exist_ok=True)
        for f, els in parts.items():
            path = HERE / "geo" / "bld" / f"{t}.json" if f == "bld" else d / f"{f}.json"
            path.write_text(json.dumps({"version": 0.6, "generator": "exctown.py (Geofabrik extract)", "elements": els}))
        print(t, {f: len(v) for f, v in parts.items()})


if __name__ == "__main__":
    main()
