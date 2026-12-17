"""Check the OSM extracts of the extra towns and build their plans.
Usage: python3 checktowns.py [--build]
Lists, per town, the files that are missing or hold an Overpass error; with --build, runs mkcity.py for complete towns."""
import json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).parent
TOWNS = ["siguiri", "beyla", "kamsar", "fria", "telimele", "dalaba", "pita", "dabola", "kouroussa", "kissidougou", "gueckedou", "macenta"]
PARTS = ["roads", "coast", "admin", "land", "poi"]


def status(path):
    if not path.exists() or path.stat().st_size == 0:
        return "absent"
    try:
        data = json.loads(path.read_text())
    except ValueError:
        return "invalide"
    remark = str(data.get("remark", ""))
    if "error" in remark.lower():
        return "erreur Overpass"
    return "ok"


def main():
    build = "--build" in sys.argv
    for town in TOWNS:
        files = {p: HERE / "geo" / "city" / town / f"{p}.json" for p in PARTS}
        files["bâtiments"] = HERE / "geo" / "bld" / f"{town}.json"
        bad = {k: s for k, f in files.items() if (s := status(f)) != "ok"}
        print(f"{town:12} {'complet' if not bad else bad}")
        if build and not bad:
            out = subprocess.run([sys.executable, str(HERE / "mkcity.py"), town], cwd=HERE, capture_output=True, text=True)
            print("   ", (out.stdout.strip().splitlines() or [""])[-1] if out.returncode == 0 else "ÉCHEC : " + out.stderr.strip()[-300:])


if __name__ == "__main__":
    main()
