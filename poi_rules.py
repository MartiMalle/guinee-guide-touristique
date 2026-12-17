# ---- landmarks. Named private entities are left out, except hotels and pharmacies (neutral directory);
# fuel stations are shown without their brand.
PRIV = re.compile(r"(?i)clinique|\bsarl\b|\bs\.?a\.?\b|\bsas\b|\bgroup\b|soci[ée]t[ée]|banque|\bbank\b|priv[ée]e?\b|polyclinique|cabinet|restaurant|supermarch|"
                  r"station[- ]service|\btotal\b|\bshell\b|\borange\b|\bmtn\b|cellcom|ecobank|\bvista\b|\buba\b|afriland|boutique|alimentation|quincaillerie|"
                  r"complexe scolaire|groupe scolaire|\bG\.?S\.?\b|[ée]cole internationale|institut priv|universit[ée] priv")
PUBLIC_HEALTH = re.compile(r"(?i)h[oô]pital|donka|ignace|sino|^cmc|centre m[ée]dical communal|centre de sant[ée]|^cs[_ ]|\bcsu\b|poste de sant[ée]|maternit[ée]|dispensaire")
POI = []
seen = set()


def poi_kind(t, n):
    a, tour, hi, hc = t.get("amenity"), t.get("tourism"), t.get("historic"), t.get("healthcare")
    if tour in ("hotel", "guest_house"):
        return "hotel"
    if a == "pharmacy" or hc == "pharmacy":
        return "pharmacy"
    if a == "fuel":
        return "fuel"
    if a in ("bank",) or t.get("operator:type") in ("private", "commercial", "business"):
        return None
    if n and PRIV.search(n):
        return None
    if a == "place_of_worship":
        return "mosque" if t.get("religion") == "muslim" else "church" if t.get("religion") == "christian" else "worship"
    if a == "hospital":
        return "hospital"
    if a in ("clinic", "doctors") or hc in ("centre", "clinic", "hospital"):
        return ("hospital" if n and re.search(r"(?i)h[oô]pital", n) else "health") if n and PUBLIC_HEALTH.search(n) else None
    if a in ("university", "college"):
        return "univ"
    if a == "school":
        return "school"
    if a == "marketplace":
        return "market"
    if a in ("townhall", "courthouse") or t.get("office") == "government":
        return "gov"
    if a in ("library", "theatre", "arts_centre", "community_centre", "cinema") or tour == "museum":
        return "culture"
    if hi or tour in ("attraction", "artwork", "viewpoint") or t.get("man_made") == "lighthouse":
        return "monument"
    if t.get("leisure") == "stadium":
        return "stadium"
    if t.get("leisure") == "park":
        return "park"
    if t.get("natural") == "beach":
        return "beach"
    if t.get("natural") == "cape":
        return "cape"
    if t.get("natural") == "peak":
        return "peak"
    if t.get("natural") == "waterfall" or t.get("waterway") == "waterfall":
        return "waterfall"
    if t.get("natural") == "cave_entrance":
        return "monument"
    if a == "ferry_terminal":
        return "ferry"
    if a in ("bus_station", "taxi") or t.get("railway") in ("station", "halt"):
        return "station"
    if t.get("aeroway") == "aerodrome":
        return "airport"
    if a in ("police", "fire_station"):
        return "service"
    if a == "post_office":
        return "post"
    if t.get("junction") or t.get("highway") in ("traffic_signals", "mini_roundabout"):
        return "junction"
    if t.get("place") == "square":
        return "square"
    if t.get("bridge") or t.get("man_made") == "bridge":
        return "bridge"
    if t.get("man_made") == "water_tower":
        return "landmark"
    return None


GENERIC = {"hotel": "Hôtel", "pharmacy": "Pharmacie", "fuel": "Station-service", "beach": "Plage", "waterfall": "Chute", "market": "Marché"}
for e in load("poi", "poi2"):
    t = e.get("tags", {})
    n = (t.get("name:fr") or t.get("name") or "").strip()
    k = poi_kind(t, n)
    if not k:
        continue
    if k == "fuel":
        n = ""
    if not n and k not in GENERIC:
        continue
    lat = e.get("lat") or e.get("center", {}).get("lat")
    lon = e.get("lon") or e.get("center", {}).get("lon")
    if lat is None or not (S0 <= lat <= N0 and W0 <= lon <= E0):
        continue
    x, y = u(lon, lat)
    key = (k, n, x // 40, y // 40)
    if key in seen:
        continue
    seen.add(key)
    POI.append({"t": k, "n": n or GENERIC[k], "x": x, "y": y})

# ---- curation of Conakry's legacy categories (public institutions only, clean names)
KEEP = {
    "univ": r"Gamal Abdel Nasser|Lansana Cont|Lansana CONTE|RECTORAT UGANC|ISSEG|ISFAD|Faculté de Médecine|Ecole Normale Supérieure|École Nationale|ENAM$|Institut Supérieur|Paramédical|^CFP |Centre de Formation Professionnelle|Bibliothèque universitaire|Institut National|Université|Universite",
    "gov": r"^(Ministère |Mairie|Commune|Cour |Tribunal|Direction|Bureau du|Gouvern|Préfecture|Prefecture|Sous-préfecture|Institut|Etat civil|Cité Ministérielle|Agence|Académie|Comité|INS$|DCE|ANA|ARMP|Centre de gestion|Assemblée|Palais)",
    "ferry": r"^(Port|Débarquadère|Débarcadère|Embarcadère|Kassa|Soro|Teminataye|Conakry)",
    "station": r"^(?!Rue |Mz |Sig )",
}
RENAME = {"Donka Hospital": "Hôpital national Donka", "Hopital Ignace Deen": "Hôpital national Ignace Deen", "Hôpital Sinoguineen": "Hôpital sino-guinéen",
          "CS_Wanindara": "Centre de santé de Wanindara", "Statut des Antilopes": "Statue des Antilopes", "Conakry": "Port de Conakry",
          "Palais Roi Mohamed V": "Palais Mohammed-V", "RECTORAT UGANC": "Université Gamal Abdel Nasser (rectorat)", "Kassa": "Embarcadère de Kassa",
          "Soro": "Embarcadère de Soro", "Teminataye": "Embarcadère de Téminétaye", "Débarquadère de Kaporo": "Débarcadère de Kaporo",
          "Ministère": None, "Mosquée": None, "Eglise": None, "Église": None, "JW.ORG": None, "Bureaux": None, "Bald": None}
cur = []
for p in POI:
    pat = KEEP.get(p["t"])
    if pat and not re.search(pat, p["n"]):
        continue
    if p["n"] in RENAME:
        if RENAME[p["n"]] is None:
            continue
        p = {**p, "n": RENAME[p["n"]]}
    cur.append(p)
POI = cur
