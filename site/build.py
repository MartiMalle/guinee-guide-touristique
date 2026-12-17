"""Assemble guinee.html: inline images (base64) and compressed map data (gzip + base64) into the template."""
import base64, gzip, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "site" / "template.html"
ASSETS = ROOT / "assets"  # photos recompressed from assets_orig (max 1280 px, JPEG q72)
OUT = pathlib.Path(sys.argv[1])
CITIES = [("conakry", "Grand Conakry", "Les cinq communes de Conakry, les îles de Loos, Dubréka et Coyah."),
          ("kindia", "Kindia", "Chef-lieu de la région de Kindia, au pied du mont Gangan."),
          ("boke", "Boké", "Chef-lieu de la région de Boké, sur le Rio Nunez."),
          ("mamou", "Mamou", "Chef-lieu de la région de Mamou, porte du Fouta-Djalon."),
          ("labe", "Labé", "Chef-lieu de la région de Labé, au cœur du Fouta-Djalon."),
          ("faranah", "Faranah", "Chef-lieu de la région de Faranah, sur le Niger naissant."),
          ("kankan", "Kankan", "Chef-lieu de la région de Kankan, sur les rives du Milo."),
          ("nzerekore", "N'Zérékoré", "Chef-lieu de la région de N'Zérékoré, en Guinée forestière.")]


def gzb64(data: bytes) -> str:
    return base64.b64encode(gzip.compress(data, 9, mtime=0)).decode()


def pack_cities():
    city, idx = {}, []
    for key, label, sub in CITIES:
        j = ROOT / "city" / f"{key}.json"
        if not j.exists():
            print("missing city", key)
            continue
        b = ROOT / "city" / f"{key}.bld"
        bld = b.read_bytes() if b.exists() else b""
        city[key] = {"t": label, "l": label, "s": sub, "d": gzb64(j.read_bytes()), "b": gzb64(bld) if bld else ""}
        d = json.loads(j.read_text(encoding="utf-8"))
        where = f"plan de {label}"
        idx += [[c["n"], f"Commune · {where}", key] for c in d["communes"]]
        idx += [[q["n"], f"Quartier · {where}", key] for q in d["quartiers"]]
        idx += [[i["n"], ("Îles de Loos" if i.get("l") else "Île") + f" · {where}", key] for i in d["islands"]]
        idx += [[p["n"], f"Lieu · {where}", key] for p in d["poi"] if len(p["n"]) > 3 and p["t"] not in ("fuel",)]
    seen, out = set(), []
    for r in idx:
        k = (r[0], r[1])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return city, out


def main():
    html = TEMPLATE.read_text(encoding="utf-8")
    images = {p.stem: "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode() for p in sorted(ASSETS.glob("*.jpg"))}
    credits = {k: v for k, v in json.loads((ROOT / "credits.json").read_text()).items() if k in images}
    city, idx = pack_cities()
    pk = {"geo": gzb64((ROOT / "geo.json").read_bytes()), "doc": gzb64((ROOT / "sitedoc.json").read_bytes()),
          "info": gzb64((ROOT / "site" / "info.json").read_bytes()), "city": city, "idx": idx}
    parts = {"@@IMAGES@@": json.dumps(images), "@@CREDITS@@": json.dumps(credits, ensure_ascii=False),
             "@@PK@@": json.dumps(pk, ensure_ascii=False, separators=(",", ":"))}
    for marker, value in parts.items():
        if html.count(marker) != 1:
            raise SystemExit(f"marker {marker} missing or duplicated")
        html = html.replace(marker, value)
    OUT.write_text(html, encoding="utf-8")
    sizes = {k: round(len(v) / 1e6, 2) for k, v in parts.items()}
    print(f"{OUT.name} — {len(images)} images, {len(city)} plans, {len(idx)} index entries, {OUT.stat().st_size / 1e6:.2f} Mo", sizes,
          {k: round((len(v['d']) + len(v['b'])) / 1e6, 2) for k, v in city.items()})


if __name__ == "__main__":
    main()
