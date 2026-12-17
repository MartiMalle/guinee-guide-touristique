"""Assemble guinee.html: inline images (base64) and compressed map data (gzip + base64) into the template."""
import ast, base64, gzip, json, math, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "site" / "template.html"
ASSETS = ROOT / "assets"  # photos recompressed from assets_orig (max 1280 px, JPEG q72)
OUT = pathlib.Path(sys.argv[1])
CITIES = [("conakry", "Grand Conakry", "Les cinq communes de Conakry, les îles de Loos, Dubréka et Coyah.", "basse", "cap"),
          ("kindia", "Kindia", "Chef-lieu de la région de Kindia, au pied du mont Gangan.", "basse", "cap"),
          ("boke", "Boké", "Chef-lieu de la région de Boké, sur le Rio Nunez.", "basse", "cap"),
          ("mamou", "Mamou", "Chef-lieu de la région de Mamou, porte du Fouta-Djalon.", "moyenne", "cap"),
          ("labe", "Labé", "Chef-lieu de la région de Labé, au cœur du Fouta-Djalon.", "moyenne", "cap"),
          ("faranah", "Faranah", "Chef-lieu de la région de Faranah, sur le Niger naissant.", "haute", "cap"),
          ("kankan", "Kankan", "Chef-lieu de la région de Kankan, sur les rives du Milo.", "haute", "cap"),
          ("nzerekore", "N'Zérékoré", "Chef-lieu de la région de N'Zérékoré, en Guinée forestière.", "forestiere", "cap"),
          ("siguiri", "Siguiri", "Chef-lieu de la région de Siguiri créée en 2026, sur le Niger, en Haute-Guinée.", "haute", "cap"),
          ("beyla", "Beyla", "Chef-lieu de la région de Beyla créée en 2026, entre forêt et savane.", "forestiere", "cap"),
          ("kamsar", "Kamsar", "Chef-lieu de la nouvelle préfecture de Kamsar (2026), port minéralier de Basse-Guinée.", "basse", "town"),
          ("fria", "Fria", "Chef-lieu de préfecture de Basse-Guinée, cité de l'alumine.", "basse", "town"),
          ("telimele", "Télimélé", "Chef-lieu de préfecture de Basse-Guinée, sur les contreforts du Fouta-Djalon.", "basse", "town"),
          ("dalaba", "Dalaba", "Chef-lieu de préfecture du Fouta-Djalon, station climatique d'altitude.", "moyenne", "town"),
          ("pita", "Pita", "Chef-lieu de préfecture du Fouta-Djalon, près des chutes de Kinkon et de Kambadaga.", "moyenne", "town"),
          ("dabola", "Dabola", "Chef-lieu de préfecture de Haute-Guinée, au pied du Fouta-Djalon.", "haute", "town"),
          ("kouroussa", "Kouroussa", "Chef-lieu de préfecture de Haute-Guinée, sur le Niger, ville natale de Camara Laye.", "haute", "town"),
          ("kissidougou", "Kissidougou", "Chef-lieu de préfecture de Haute-Guinée, carrefour vers la Guinée forestière.", "haute", "town"),
          ("gueckedou", "Guéckédou", "Chef-lieu de préfecture de Guinée forestière, près des frontières sierra-léonaise et libérienne.", "forestiere", "town"),
          ("macenta", "Macenta", "Chef-lieu de préfecture de Guinée forestière, en pays toma.", "forestiere", "town")]


def gzb64(data: bytes) -> str:
    return base64.b64encode(gzip.compress(data, 9, mtime=0)).decode()


def city_frames():
    """Frame of each city plan from mkcity.py: [west, north, cos(lat), metres per unit], for the 'you are here' marker."""
    src = (ROOT / "mkcity.py").read_text(encoding="utf-8")
    start = src.index("CITIES = {") + len("CITIES = ")
    end = src.index("\n}\n", start) + 2
    out = {}
    for key, cfg in ast.literal_eval(src[start:end]).items():
        w, s_, e, n = cfg["frame"]
        out[key] = [w, n, round(math.cos(math.radians((s_ + n) / 2)), 6), 2.0]
    return out


def pack_cities():
    city, idx, frames = {}, [], city_frames()
    for key, label, sub, region, group in CITIES:
        j = ROOT / "city" / f"{key}.json"
        if not j.exists():
            print("missing city", key)
            continue
        b = ROOT / "city" / f"{key}.bld"
        bld = b.read_bytes() if b.exists() else b""
        city[key] = {"t": label, "l": label, "s": sub, "r": region, "g": group, "geo": frames.get(key), "d": gzb64(j.read_bytes()), "b": gzb64(bld) if bld else ""}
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
          "info": gzb64((ROOT / "site" / "info.json").read_bytes()), "city": city, "idx": idx,
          "relief": base64.b64encode((ROOT / "relief.jpg").read_bytes()).decode(), "route": gzb64((ROOT / "route.bin").read_bytes()),
          "cul": gzb64((ROOT / "site" / "culture.json").read_bytes())}
    parts = {"@@IMAGES@@": json.dumps(images), "@@CREDITS@@": json.dumps(credits, ensure_ascii=False),
             "@@PK@@": json.dumps(pk, ensure_ascii=False, separators=(",", ":")),
             "/*@@EXTRAS@@*/": (ROOT / "site" / "extras.js").read_text(encoding="utf-8"),
             "/*@@CULTURE@@*/": (ROOT / "site" / "culture.js").read_text(encoding="utf-8"),
             "/*@@LANG@@*/": (ROOT / "site" / "lang.js").read_text(encoding="utf-8"),
             "/*@@VOYAGE@@*/": (ROOT / "site" / "voyage.js").read_text(encoding="utf-8")
                 .replace("@@VDATA@@", (ROOT / "site" / "voyage.json").read_text(encoding="utf-8")),
             "/*@@USAGE@@*/": (ROOT / "site" / "usage.js").read_text(encoding="utf-8"),
             "@@FONT_ADLAM@@": base64.b64encode((ROOT / "site" / "fonts" / "adlam.ttf").read_bytes()).decode(),
             "@@FONT_NKO@@": base64.b64encode((ROOT / "site" / "fonts" / "nko.ttf").read_bytes()).decode()}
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
