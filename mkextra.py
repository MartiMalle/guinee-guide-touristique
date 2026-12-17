"""Adds to geo.json: the 11 prefectures created on 20 August 2026 (piste 9) and OSM mobile antennas (piste 6).

New prefectures: their official limits are not published yet, so each is drawn as the homonymous former
sous-préfecture (its likely core). Dialakoro is left without a shape: the only sous-préfecture of that name in
geoBoundaries lies in Dinguiraye (Faranah region), not in the Kankan region named by the decree.
"""
import json, math, pathlib, sys

HERE = pathlib.Path(__file__).parent
LON0, LAT1 = -15.25, 12.85
COS = math.cos(math.radians(10))
K = 1000 / ((-7.45 - LON0) * COS)
NEW = [("Kamsar", "Boké", "Kamsar"), ("Timbo", "Mamou", "Timbo"), ("Tokounou", "Kankan", "Tokounou"), ("Dialakoro", "Kankan", None),
       ("Sabadou-Baranama", "Kankan", "Sabadou-Baranama"), ("Doko", "Siguiri", "Doko"), ("Siguirini", "Siguiri", "Siguirini"),
       ("Kintinian", "Siguiri", "Kintinian"), ("Sinko", "Beyla", "Sinko"), ("Kouankan", "Beyla", "Kouankan"), ("Karala", "Beyla", "Karala")]


def px(lon, lat):
    return [round((lon - LON0) * COS * K, 1), round((LAT1 - lat) * K, 1)]


def main(antennas_path):
    path = HERE / "geo.json"
    geo = json.loads(path.read_text())
    subs = {s["n"]: s for s in geo["subs"]}
    newpref = []
    for name, region, sub in NEW:
        s = subs.get(sub) if sub else None
        newpref.append({"n": name, "reg": region, "r": s["r"] if s else None, "d": s["d"] if s else None,
                        "lx": s["lx"] if s else None, "ly": s["ly"] if s else None, "was": s["p"] if s else None})
    geo["newpref"] = newpref
    els = json.loads(pathlib.Path(antennas_path).read_text())["elements"]
    ant = []
    for e in els:
        lat, lon = (e.get("lat"), e.get("lon")) if "lat" in e else (e.get("center", {}).get("lat"), e.get("center", {}).get("lon"))
        if lat is not None:
            ant.append(px(lon, lat))
    geo["ant"] = ant
    path.write_text(json.dumps(geo, ensure_ascii=False, separators=(",", ":")))
    print(len([p for p in newpref if p["d"]]), "new prefectures drawn,", len(ant), "antennas")


if __name__ == "__main__":
    main(sys.argv[1])
