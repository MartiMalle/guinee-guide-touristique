"""Build site/culture.json (« Récits et culture ») from the Perplexity research in dl_culture/culture/*.json.
Usage: python3 mkculture.py
Curates the raw research: keeps only substantive place stories, fixes timeline periods,
removes empty or commercial mentions, and normalises the conservation status of species."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).with_name("pylib")))
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = pathlib.Path(__file__).parent
RAW = HERE / "dl_culture" / "culture"
OUT = HERE / "site" / "culture.json"

# Place stories worth showing: (place index, element index) — the rest only said "listed in a directory".
KEEP_LEG = {(2, 0), (48, 0), (48, 1), (54, 0), (57, 0), (57, 1), (62, 0), (75, 0), (85, 0)}
# Timeline periods, in display order.
PERIODS = [("ancien", "Origines"), ("royaumes", "Empires et royaumes"), ("colonial", "Contacts européens et colonisation"),
           ("independance", "Indépendance et Première République"), ("contemporain", "Depuis 1984"), ("culture", "Culture et sport")]
FIRST_REPUBLIC = {"Camp Boiro", "Débarquement portugais à Conakry", "Révolte des femmes"}
DROP_EVENTS = {"La colonie distincte des Rivières du Sud", "Repère culturel et limite documentaire", "Report des élections législatives"}
RENAME_EVENTS = {"Référendum et indépendance de la Guinée": "Le « non » du 28 septembre 1958"}
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
DROP_FETES = {"Achoura ou Tamkharit", "Cérémonies familiales où le fonio est servi",
              "Cérémonies familiales peules : naissance, mariage et funérailles",
              "Exposition artisanale kissi dans le cadre des 72 Heures du Livre"}
DROP_PLATS = {"Bouillie (seri)", "Poisson braisé et riz"}
STATUS = [("en danger critique", "CR"), ("en danger", "EN"), ("vulnérable", "VU"), ("quasi menac", "NT"), ("préoccupation mineure", "LC")]
PREFIX = re.compile(r"^(Origines|Action|Mémoire aujourd’hui en Guinée|Mémoire aujourd'hui en Guinée)\s*[—–-]\s*")
NOTE = re.compile(r"\s*\[(Sources?|La date)[^\]]*\]")
CITE = re.compile(r"\s*\[\d+(?:,\s*\d+)*\]")


def clean(s):
    return CITE.sub("", NOTE.sub("", PREFIX.sub("", (s or "").strip()))).strip()


def urls(lst):
    return [u for u in dict.fromkeys(lst or []) if re.match(r"^https?://", u)][:6]


def load(name):
    return json.loads((RAW / f"{name}.json").read_text())["data"]


def legends():
    out = {}
    for f in sorted(RAW.glob("leg*.json")):
        for lieu in json.loads(f.read_text())["data"]["lieux"]:
            els = [e for n, e in enumerate(lieu["elements"]) if (lieu["i"], n) in KEEP_LEG]
            if els:
                out[str(lieu["i"])] = {"e": [[e["type"], clean(e["titre"]), clean(e["texte"])] for e in els],
                                       "s": urls([u for e in els for u in e["sources"]])}
    return out


def date_key(e):
    """Year, then month and day when the date gives them, so that 28 September comes before 2 October."""
    low = e["date"].lower()
    month = next((i + 1 for i, m in enumerate(MONTHS) if m in low), 0)
    day = next((int(t.rstrip("er")) for t in low.replace("–", " ").split() if t.rstrip("er").isdigit() and len(t.rstrip("er")) <= 2), 0)
    return (e["annee"], month, day)


def event_period(e):
    if e["titre"] in FIRST_REPUBLIC:
        return "independance"
    if e["titre"].startswith("Premiers contacts portugais"):
        return "colonial"
    return e["categorie"]


def timeline():
    evs = [e for f in ("frise1", "frise2") for e in load(f)["evenements"] if e["titre"] not in DROP_EVENTS]
    for e in evs:
        if e["titre"].startswith("Fin de la Première République"):
            e.update(date="3 avril 1984", texte="Le président Ahmed Sékou Touré meurt le 26 mars 1984. Le 3 avril, des militaires prennent le pouvoir, abolissent les institutions de la Première République et annoncent la Deuxième République.")
    evs.sort(key=date_key)
    evs = [{**e, "titre": RENAME_EVENTS.get(e["titre"], e["titre"])} for e in evs]
    return [{"a": e["annee"], "d": clean(e["date"]), "t": clean(e["titre"]), "x": clean(e["texte"]), "p": event_period(e), "s": urls(e["sources"])} for e in evs]


def figures():
    out = []
    for n in range(4):
        for x in load(f"fig{n}")["figures"]:
            out.append({"n": clean(x["nom"]), "d": clean(x["dates"]), "r": clean(x["role"]), "g": clean(x["region"]),
                         "z": clean(x["resume"]), "p": [clean(p) for p in x["paragraphes"]], "l": [clean(l) for l in x["lieux"]], "s": urls(x["sources"])})
    return out


def status_code(s):
    low = s.lower()
    return next((code for key, code in STATUS if key in low), "")


def species():
    out = []
    for f in ("faune1", "faune2", "flore"):
        for x in load(f)["especes"]:
            out.append({"n": clean(x["nom"]), "sc": clean(x["nom_scientifique"]), "k": x["type"], "o": clean(x["ou"]),
                        "st": clean(x["statut"]), "c": "" if ";" in x["nom_scientifique"] else status_code(x["statut"]), "p": [clean(p) for p in x["texte"]],
                        "a": clean(x["a_savoir"]), "s": urls(x["sources"])})
    return out


def fetes():
    out = []
    for n in range(5):
        for x in load(f"fete{n}")["fetes"]:
            if x["nom"] in DROP_FETES:
                continue
            lieu = "N’Zérékoré" if x["lieu"].startswith("N’Zérékoré, lieu indiqué comme hôtel") else clean(x["lieu"])
            out.append({"n": clean(x["nom"]), "g": n, "l": lieu, "pe": clean(x["periode"]), "m": x["mois"], "k": x["type"],
                        "x": clean(x["texte"]), "s": urls(x["sources"])})
    return out


def plats():
    out = []
    for f in ("cuisine1", "cuisine2"):
        for x in load(f)["plats"]:
            if x["nom"] in DROP_PLATS:
                continue
            out.append({"n": clean(x["nom"]), "an": clean(x["autres_noms"]), "g": clean(x["region"]), "k": x["type"],
                        "x": clean(x["texte"]), "i": [clean(i) for i in x["ingredients"]], "e": [clean(e) for e in x["etapes"]], "s": urls(x["sources"])})
    return out


def music():
    m1, m2 = load("musique1"), load("musique2")
    strip = lambda s: clean(s).replace(" selon sa biographie publiée par Lusafrica", "")
    return {"ins": [{"n": clean(x["nom"]), "pe": clean(x["peuple"]), "x": strip(x["texte"]), "s": urls(x["sources"])} for x in m1["instruments"]],
            "ens": [{"n": clean(x["nom"]), "d": clean(x["annees"]), "x": strip(x["texte"]), "e": x["a_ecouter"], "s": urls(x["sources"])} for x in m1["ensembles"]],
            "art": [{"n": clean(x["nom"]), "d": clean(x["dates"]), "x": strip(x["texte"]), "e": x["a_ecouter"], "s": urls(x["sources"])} for x in m2["artistes"]]}


def region_points():
    """Interior label point of each natural region, in the national map's units."""
    out = {}
    for key, reg in json.loads((HERE / "geo.json").read_text())["regions"].items():
        rings = [[tuple(map(float, pt.split())) for pt in re.findall(r"-?[\d.]+ -?[\d.]+", sub)] for sub in reg["d"].split("M")[1:]]
        shape = unary_union([Polygon(r).buffer(0) for r in rings if len(r) > 2])
        p = shape.representative_point()
        out[key] = [round(p.x, 1), round(p.y, 1)]
    return out


def main():
    data = {"leg": legends(), "per": PERIODS, "ev": timeline(), "fig": figures(), "esp": species(),
            "fete": fetes(), "plat": plats(), "mus": music(), "rpt": region_points()}
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    if re.search(r"Lusafrica|hôtel Nimba", text):
        raise SystemExit("commercial mention left in culture.json")
    OUT.write_text(text)
    print(OUT.name, len(text) // 1024, "Ko", {k: len(v) for k, v in data.items()})


if __name__ == "__main__":
    main()
