"""Country-wide public landmarks for the regional maps -> geo.json["lm"] = {region: [[x, y, kind, name], ...]}."""
import json, math, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).with_name("pylib")))
from shapely.geometry import shape, Point
from shapely.ops import unary_union
from shapely.prepared import prep

HERE = pathlib.Path(__file__).parent
SRC = (HERE / "mkcity.py").read_text(encoding="utf-8")
a = SRC.index("PRIV = re.compile")
b = SRC.index("\n    return None\n", SRC.index("def poi_kind")) + len("\n    return None\n")
exec(SRC[a:b])  # PRIV, PUBLIC_HEALTH, poi_kind: same rules as the city plans
NET_SRC = (HERE / "mknet.py").read_text(encoding="utf-8")
exec(NET_SRC[NET_SRC.index("LON0, LAT1"):NET_SRC.index("def num")])  # px()

KEEP = {"hospital", "health", "pharmacy", "market", "gov", "univ", "hotel", "monument", "waterfall", "culture", "stadium", "station", "post", "peak", "cape", "airport", "ferry"}
MAX_PER_REGION = 1400


def main():
    geo_path = HERE / "geo.json"
    geo = json.loads(geo_path.read_text())
    adm = json.loads((HERE / "geo" / "adm2.geojson").read_text())
    names = {"Boke": "Boké", "Dubreka": "Dubréka", "Forecariah": "Forécariah", "Gueckedou": "Guéckédou", "Kerouane": "Kérouané",
             "Labe": "Labé", "Lelouma": "Lélouma", "Nzerekore": "N'Zérékoré", "Telimele": "Télimélé", "Tougue": "Tougué"}
    pref_region = {p["n"]: p["r"] for p in geo["prefs"]}
    regs = {}
    for f in adm["features"]:
        n = names.get(f["properties"]["shapeName"], f["properties"]["shapeName"])
        regs.setdefault(pref_region[n], []).append(shape(f["geometry"]).buffer(0))
    regs = {r: prep(unary_union(g).buffer(0.03)) for r, g in regs.items()}
    data = json.loads((HERE / "geo" / "net" / "gnpoi.json").read_text())
    out, seen = {r: [] for r in regs}, set()
    for e in data.get("elements", []):
        t = e.get("tags", {})
        lat, lon = (e.get("lat"), e.get("lon")) if "lat" in e else (e.get("center", {}).get("lat"), e.get("center", {}).get("lon"))
        name = (t.get("name:fr") or t.get("name") or "").strip()
        if lat is None or not name or len(name) < 3:
            continue
        kind = poi_kind(t, name)
        if kind not in KEEP:
            continue
        x, y = px(lon, lat)
        key = (kind, name.lower(), round(x), round(y))
        if key in seen:
            continue
        seen.add(key)
        reg = next((r for r, g in regs.items() if g.contains(Point(lon, lat))), None)
        if reg:
            out[reg].append([round(x, 1), round(y, 1), kind, name])
    prio = {k: i for i, k in enumerate(["airport", "hospital", "gov", "market", "univ", "station", "monument", "waterfall", "peak", "health", "stadium", "culture", "pharmacy", "hotel", "post", "ferry", "cape"])}
    for r in out:
        out[r].sort(key=lambda p: prio.get(p[2], 99))
        out[r] = out[r][:MAX_PER_REGION]
    geo["lm"] = out
    geo_path.write_text(json.dumps(geo, ensure_ascii=False, separators=(",", ":")))
    print({r: len(v) for r, v in out.items()}, f"{len(json.dumps(out, ensure_ascii=False)) // 1024} Ko")


if __name__ == "__main__":
    main()
