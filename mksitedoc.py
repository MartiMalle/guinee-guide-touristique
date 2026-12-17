"""Build sitedoc.json (index -> fiche) from the Perplexity research, cleaned for publication."""
import json, re, pathlib

HERE = pathlib.Path(__file__).parent
sites = json.loads((HERE / "sites.json").read_text())
fiches = json.loads((HERE / "dl_fiches" / "all.json").read_text())
images = json.loads((HERE / "siteimg.json").read_text()) if (HERE / "siteimg.json").exists() else {}

# commercial / promotional sources are not linked (no private entities on the site)
BLOCK = ("tripadvisor", "petitfute", "lonelyplanet", "viajacongus", "miranasstourisme", "zalymerveille", "zalyconnect",
         "kanaga-at", "voyageavecnous", "explander", "tourhq", "alorigatours", "ucpa", "trecom", "le-voyage-autrement",
         "thecandytrail", "meridiela", "westafricatourism", "africa-ata", "discoverourglobe", "explworld", "magicport",
         "marineradar", "mapcarta", "pdfhost", "harmatest", "webguine", "mammalwatching", "sqspcdn", "altwym",
         "guineepolitique", "africa-energy", "planete7", "foutatourisme", "visitconakry", "findtourguide", "booking")

OUTLETS = [(r"Guin[ée]e ?news|Guineenews", "la presse guinéenne"), (r"Guin[ée]e ?matin|Guineematin", "la presse guinéenne"),
           (r"Africaguin[ée]e", "la presse guinéenne"), (r"Ledjely", "la presse guinéenne"),
           (r"(le |du )?Petit Fut[ée]", "des guides de voyage"), (r"(le |du )?Lonely Planet", "des guides de voyage"),
           (r"Wikip[ée]dia", "les encyclopédies"), (r"Tripadvisor", "des récits de voyageurs")]
META = [(r"[Ll]es sources consultées", lambda m: m.group(0)[0] + "es documents disponibles"),
        (r"[Ll]es sources disponibles", lambda m: m.group(0)[0] + "es documents disponibles"),
        (r"selon les sources consultées", "selon les documents disponibles"),
        (r"des sources consultées", "des documents disponibles"),
        (r"aux sources consultées", "aux documents disponibles"),
        (r"[Ll]a presse guinéenne(,| ) la presse guinéenne", "La presse guinéenne")]


def clean(t):
    t = t.strip()
    for pat, rep in OUTLETS + META:
        t = re.sub(pat, rep, t)
    t = re.sub(r"\s*\[\d+(?:,\s*\d+)*\]", "", t)  # citation markers
    t = re.sub(r"(^|[.!?]\s+)(la presse|des guides|les encyclopédies|des récits)", lambda m: m.group(1) + m.group(2)[0].upper() + m.group(2)[1:], t)
    return re.sub(r"\s{2,}", " ", t)


def keep(u):
    return u.startswith("http") and not any(b in u for b in BLOCK)


used, out = set(), {}
for i, s in enumerate(sites):
    j = next(k for k, f in enumerate(fiches) if k not in used and f["want"] == s["site"])
    used.add(j)
    f = fiches[j]
    src = list(dict.fromkeys(u.split("#")[0] for u in f["sources"] if keep(u)))[:5]
    d = {"p": [clean(p) for p in f["paragraphes"] if p.strip()], "r": clean(f["recit"]), "c": clean(f["conseil"]), "f": f["fiabilite"], "src": src}
    d.update(images.get(str(i), {}))
    out[i] = d
(HERE / "sitedoc.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
txt = json.dumps(out, ensure_ascii=False)
print("fiches", len(out), "KB", len(txt.encode()) // 1024, "left meta:", len(re.findall("sources consult", txt)),
      "outlets:", len(re.findall("(?i)guin[ée]e ?news|africaguin|petit fut", txt)))
