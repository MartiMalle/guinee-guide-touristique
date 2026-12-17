"""Build site/voyage.json (practical-travel texts) from the research saved in dl_prat/research.json.

Only the editorial texts are kept: sources pointing to commercial travel sites are dropped,
and no company is named (site rule: no private entities except hotels and pharmacies).
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "dl_prat" / "research.json"
OUT = ROOT / "site" / "voyage.json"


def texts(items, title="titre", body="texte"):
    return [[i[title], i[body]] for i in items]


def main():
    r = json.loads(RESEARCH.read_text(encoding="utf-8"))
    loos = [{"ile": l["ile"], "depart": l["depart"], "duree": l["duree"], "horaires": l["horaires"],
             "prix": l["prix_gnf"], "confirme": l["confirme"]} for l in r["loos"]["liaisons"]]
    gares = [[g["nom"], g["destinations"] if not g["destinations"].startswith("null") else g["destinations"][7].upper() + g["destinations"][8:], g["note"]]
             for g in r["gares"]["gares"]]
    data = {"pmr": texts(r["pmr"]["rubriques"]), "brousse": texts(r["gares"]["fonctionnement"]),
            "gares": gares, "loos": loos, "loosTips": texts(r["loos"]["conseils"])}
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(OUT.name, round(OUT.stat().st_size / 1e3, 1), "ko")


if __name__ == "__main__":
    main()
