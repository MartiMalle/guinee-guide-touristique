"""Offline routing graph for the whole country (piste 1) -> route.bin (varints).

Vertices are road junctions and dead ends; edges keep their simplified shape, length, road class and surface.
Layout (all unsigned varints, signed values zigzag-encoded):
  nV, then per vertex dx, dy (delta from previous vertex, 1/50 map unit)
  nE, then per edge: a, b, length (10 m), class*3+surface, nPts, then nPts deltas (from a, 1/50 unit)
Class: 0 trunk, 1 primary, 2 secondary, 3 tertiary, 4 unclassified. Surface: 0 paved, 1 unpaved, 2 unknown.
"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).with_name("pylib")))
from shapely.geometry import LineString

HERE = pathlib.Path(__file__).parent
NET = HERE / "geo" / "net"
LON0, LAT1 = -15.25, 12.85
COS = math.cos(math.radians(10))
K = 1000 / ((-7.45 - LON0) * COS)
Q = 50  # quantisation: 1/50 map unit (about 17 m)
SIMPLIFY = 0.25  # map units (about 210 m)
CLASS = {"motorway": 0, "trunk": 0, "primary": 1, "secondary": 2, "tertiary": 3, "unclassified": 4}
PAVED = {"asphalt", "paved", "concrete", "paving_stones", "sett", "chipseal"}
UNPAVED = {"unpaved", "ground", "dirt", "compacted", "laterite", "gravel", "fine_gravel", "sand", "earth", "mud", "grass"}


def px(lon, lat):
    return ((lon - LON0) * COS * K, (LAT1 - lat) * K)


def hav(a, b):
    (lo1, la1), (lo2, la2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2)
    d = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(d))


def zz(v):
    return (v << 1) ^ (v >> 63)


def varint(v, out):
    while v >= 0x80:
        out.append((v & 0x7F) | 0x80)
        v >>= 7
    out.append(v)


def ways():
    for name in ("major", "unc"):
        for e in json.loads((NET / f"{name}.json").read_text())["elements"]:
            t = e.get("tags", {})
            hw = t.get("highway", "").replace("_link", "")
            if e["type"] != "way" or hw not in CLASS or len(e.get("nodes", [])) < 2 or len(e.get("geometry", [])) != len(e["nodes"]):
                continue
            s = t.get("surface")
            surf = 0 if s in PAVED else 1 if s in UNPAVED else 2
            yield e["nodes"], [(g["lon"], g["lat"]) for g in e["geometry"]], CLASS[hw], surf


def main():
    W = list(ways())
    use = {}
    for nodes, _, _, _ in W:
        for i, n in enumerate(nodes):
            use[n] = use.get(n, 0) + (2 if i in (0, len(nodes) - 1) else 1)
    vid, verts, edges = {}, [], []

    def vert(n, ll):
        if n not in vid:
            vid[n] = len(verts)
            verts.append(px(*ll))
        return vid[n]

    for nodes, geom, cls, surf in W:
        start = 0
        for i in range(1, len(nodes)):
            if use[nodes[i]] >= 2 or i == len(nodes) - 1:
                seg = geom[start:i + 1]
                a, b = vert(nodes[start], geom[start]), vert(nodes[i], geom[i])
                length = sum(hav(seg[j], seg[j + 1]) for j in range(len(seg) - 1))
                pts = [px(*p) for p in seg]
                mid = list(LineString(pts).simplify(SIMPLIFY).coords)[1:-1] if len(pts) > 2 else []
                if a != b:
                    edges.append((a, b, length, cls, surf, mid))
                start = i
    out = bytearray()
    varint(len(verts), out)
    qx = qy = 0
    Qv = [(round(x * Q), round(y * Q)) for x, y in verts]
    for x, y in Qv:
        varint(zz(x - qx), out); varint(zz(y - qy), out); qx, qy = x, y
    varint(len(edges), out)
    for a, b, length, cls, surf, mid in edges:
        varint(a, out); varint(b, out); varint(max(1, round(length / 10)), out); varint(cls * 3 + surf, out); varint(len(mid), out)
        lx, ly = Qv[a]
        for x, y in mid:
            x, y = round(x * Q), round(y * Q)
            varint(zz(x - lx), out); varint(zz(y - ly), out); lx, ly = x, y
    (HERE / "route.bin").write_bytes(bytes(out))
    km = sum(e[2] for e in edges) / 1000
    print(len(verts), "vertices,", len(edges), "edges,", round(km), "km,", len(out) // 1024, "KB")


if __name__ == "__main__":
    main()
