"""Pick an image for every site: a real photo when one exists, otherwise a clearly-labelled illustration."""
import json, re, pathlib

HERE = pathlib.Path(__file__).parent
sites = json.loads((HERE / "sites.json").read_text())
credits = json.loads((HERE / "credits.json").read_text())
ONT = "Office national du tourisme de Guinée, guide 2023"

# exact photos of the place itself
REAL = {9: "voile", 10: "kilissi", 62: "ditinn", 73: "kambadaga", 162: "nimba", 167: "chimp", 65: "fougoumbamosque",
        37: "belair", 33: "farenya", 88: "damemali", 40: "rionunez"}
ILL = {112: ("nigerkou1900", "le Niger à Kouroussa, vers 1900"), 111: ("nigerkou", "le Niger à Kouroussa"),
       23: ("gangan", "sentier du mont Gangan, Kindia"), 13: ("gangan", "relief de la préfecture de Kindia"),
       17: ("gangan", "relief de la préfecture de Kindia"), 18: ("gangan", "relief de la préfecture de Kindia"),
       110: ("mosqueechaume", "mosquée au toit de chaume, préfecture de Dabola"), 12: ("marigot", "cours d'eau à Kindia"),
       19: ("marigot", "cours d'eau à Kindia"), 27: ("marigot", "cours d'eau à Kindia"), 7: ("habitat", "habitat traditionnel, Kindia")}
CAP = {"kindiafall": "chute en Basse Guinée", "forestfall": "chute en forêt guinéenne", "waterfallmist": "chute dans la forêt",
       "foutafalls": "cascade du Fouta Djallon", "kambarainbow": "chute du Fouta Djallon", "coast": "littoral guinéen",
       "islandaerial": "île du littoral guinéen", "beachumbrella": "plage de Basse Guinée", "niger": "le Niger à Kankan",
       "liana": "pont de lianes en Guinée Forestière", "foutabridge": "arche rocheuse du Fouta Djallon", "cliff": "relief rocheux guinéen",
       "nimbahill": "colline de Guinée Forestière", "fougoumbamosque": "mosquée du Fouta Djallon", "fougoumbahut": "case traditionnelle du Fouta",
       "villagemali": "village du Fouta Djallon", "nimbamask": "masque de Guinée Forestière", "basket": "artisanat guinéen",
       "kilissi": "bassins naturels de Kilissi", "balafon": "balafon mandingue", "elephant": "faune sauvage", "chimp": "chimpanzé de Bossou",
       "samory": "l'almamy Samory Touré", "island": "île du littoral guinéen", "street": "rue d'une ville guinéenne"}
FALLS = {"basse": ["kindiafall", "kilissi"], "moyenne": ["foutafalls", "kambarainbow", "ditinn"], "haute": ["waterfallmist", "kindiafall"],
         "forestiere": ["forestfall", "waterfallmist"]}
RULES = [  # (pattern, region-aware chooser)
    (r"pont de liane", lambda r, i: "liana"),
    (r"pont (naturel|de dieu|rocheux)", lambda r, i: "foutabridge"),
    (r"\bchute|cascade", lambda r, i: FALLS[r][i % len(FALLS[r])]),
    (r"sosso bala", lambda r, i: "balafon"),
    (r"samory", lambda r, i: "samory"),
    (r"mosqu", lambda r, i: "fougoumbamosque"),
    (r"\b(plage|baie|île|wharf)", lambda r, i: ["coast", "islandaerial", "beachumbrella"][i % 3] if r == "basse" else "niger"),
    (r"masques|statuettes|artisanal|musée", lambda r, i: "nimbamask" if r == "forestiere" else "basket"),
    (r"éléphant|léopard", lambda r, i: "elephant"),
    (r"chimpanz|primatolog", lambda r, i: "chimp"),
    (r"\b(mare|étang|lac|source|eaux|poissons|aquarium)", lambda r, i: "niger" if r == "haute" else "kilissi"),
    (r"\b(mont|montagne|massif|col|falaise|pic|dame|pierre|dalles|roche|rangée|sculpture|échelles|coupe|grotte)", lambda r, i: "nimbahill" if r == "forestiere" else "cliff"),
    (r"\b(forêt|réserve|parc|jardin|reboisement|palmiers|arbre|fromager|baobab|zone de chasse)", lambda r, i: "forestfall" if r == "forestiere" else ("nimbahill" if r == "moyenne" else "niger" if r == "haute" else "coast")),
    (r"\b(village|case|cité|villa|résidence)", lambda r, i: "villagemali" if r == "moyenne" else "fougoumbahut" if r == "haute" else "street"),
]

out = {}
for i, s in enumerate(sites):
    name = s["site"].lower()
    if i in REAL:
        k = REAL[i]
        c = credits.get(k)
        credit = f'{c.get("artist","").strip() or "Auteur inconnu"} · {c.get("license","")} · Wikimedia Commons' if c else ONT
        out[str(i)] = {"img": k, "real": True, "credit": credit}
        continue
    if i in ILL:
        out[str(i)] = {"img": ILL[i][0], "real": False, "cap": ILL[i][1]}
        continue
    if re.search(r"\b(pierre|dalles|rangée|sculpture|polissoir|coupe)", name):
        out[str(i)] = {"img": "rocher", "real": False, "cap": "affleurement rocheux en Guinée"}
        continue
    for pat, fn in RULES:
        if re.search(pat, name):
            k = fn(s["id"], i)
            out[str(i)] = {"img": k, "real": False, "cap": CAP.get(k, "")}
            break
(HERE / "siteimg.json").write_text(json.dumps(out, ensure_ascii=False, indent=0))
from collections import Counter
print(len(out), "of", len(sites), Counter(v["img"] for v in out.values()).most_common())
print("fallback to region image:", [s["site"] for i, s in enumerate(sites) if str(i) not in out])
