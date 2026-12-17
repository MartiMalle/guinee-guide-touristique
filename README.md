# Guinée — La perle de l'Afrique de l'Ouest

En ligne : https://martimalle.github.io/guinee-guide-touristique/ (GitHub Pages, branche `main`, `index.html` redirige vers `guinee.html`).

Site touristique premium sur la Guinée, en un seul fichier HTML autonome (`guinee.html`, environ 16 Mo). Il fonctionne hors ligne : images, cartes et données sont intégrées au fichier.

Il est construit à partir du *Guide touristique de la Guinée 2023* de l'Office national du tourisme, enrichi et mis à jour en décembre 2026.

## Contenu

- Les quatre régions naturelles et 174 lieux documentés, avec fiches, photos, légendes, traditions orales et faits marquants.
- Carte nationale et cartes détaillées des 4 régions : préfectures, sous-préfectures, villages, hameaux, routes selon leur revêtement, pistes, rail, bacs, aéroports et repères.
- Plans de villes, rue par rue : Grand Conakry (avec les îles de Loos, Dubréka et Coyah), les chefs-lieux de région (Kindia, Boké, Mamou, Labé, Faranah, Kankan, N'Zérékoré, Siguiri, Beyla) et d'autres chefs-lieux de préfecture (Kamsar, Fria, Télimélé, Dalaba, Pita, Dabola, Kouroussa, Kissidougou, Guéckédou, Macenta). Ils montrent les quartiers, les bâtiments et les lieux publics, avec un bouton « Me situer ».
- Itinéraires hors ligne entre deux lieux (plus de 80 000 km de routes et de pistes) : distance, durée estimée, part bitumée, option saison des pluies.
- Relief ombré, calque « saison des pluies », antennes mobiles recensées dans OpenStreetMap.
- Export de chaque carte en PDF A4 ou A3 et en image PNG ; bouton « Signaler une erreur » sur chaque fiche.
- Découpage administratif après la réforme du 20 août 2026 : 9 régions administratives et Conakry, 44 préfectures ; les 11 nouvelles préfectures sont esquissées par leur sous-préfecture homonyme en attendant les tracés officiels.
- Récits et culture rattachés aux lieux : légendes, fêtes, figures, musique, faune et flore et événements sont posés sur les cartes (calque « Récits et culture », losanges roses par localité et par région) et listés dans la fiche de chaque lieu ; frise chronologique, portraits et carnet de recettes ; lecture à voix haute avec la voix française de l'appareil.
- Langues : lexiques de six langues dont le kissi, écoute approximative de chaque mot, transcription automatique du pular en adlam et du malinké en N'ko, cartes mémoire et quiz.
- Voyage pratique : boîte à outils (budget du séjour, convertisseur au fixing de la BCRG, taxis-brousse et gares routières, pirogues vers les îles de Loos, liste à cocher avant le départ, mobilité réduite), bouton SOS sur tout le site, itinéraires tracés sur la carte.
- Usage : carnet de voyage (lieux favoris et notes, enregistrés sur l'appareil), partage d'une fiche-lieu par lien direct, recherche vocale, galerie photo par région avec auteurs et licences, application installable et consultable hors ligne depuis GitHub Pages (`manifest.webmanifest`, `sw.js`, icônes et aperçu `og.jpg` dessinés par `site/mkicons.py`).
- Ambassades et organisations internationales, guide pratique 2026, annuaire neutre de l'hébergement, lexiques soussou, pular, malinké, kpèlè et toma.

Les entreprises et la publicité privée sont exclues. Hôtels et pharmacies sont nommés comme dans un annuaire neutre. Les stations-service apparaissent sans leur marque.

## Construire le site

```bash
python3 site/build.py guinee.html
```

`site/template.html` contient la page, les styles et le code. `site/build.py` y intègre :

- les photos (`assets/`) ;
- les crédits (`credits.json`) ;
- les données, compressées en gzip puis base64 et décodées dans le navigateur : `geo.json`, `sitedoc.json`, `site/info.json`, et `city/*.json` avec `city/*.bld` pour les bâtiments.

Le fichier final doit rester sous 16 Mio, la limite des artefacts Claude.

## Régénérer les données

Ces étapes demandent `shapely` (`pip install shapely`) et un accès à l'API Overpass d'OpenStreetMap.

| Étape | Scripts |
|---|---|
| Téléchargements OpenStreetMap (non versionnés, environ 1 Go dans `geo/`) | `fetchnet.sh`, `fetchminor.sh`, `fetchcky.sh`, `fetchcity.sh`, `fetchext.sh`, `fetchcorner.sh`, `fetch9.sh`, `fetch18.sh` |
| Carte nationale et régionale | `mkmap.py`, `mknet.py`, `mklm.py` → `geo.json` |
| Plans des villes | `fetchtown1.sh <ville>` (Overpass) ou, si les serveurs sont saturés, `exctown.py guinea-latest.osm.pbf` (extrait Geofabrik) ; puis `checktowns.py --build`, qui lance `mkcity.py <ville>` → `city/<ville>.json` et `city/<ville>.bld` |
| Itinéraires | `mkroute.py` → `route.bin` (graphe routier à partir de `geo/net/major.json` et `geo/net/unc.json`) |
| Relief | tuiles Terrarium (AWS Terrain Tiles, zoom 9) → `hillshade.py <dossier des tuiles> relief.jpg` |
| Nouvelles préfectures et antennes | `mkextra.py <antennes.json>` → ajoute `newpref` et `ant` à `geo.json` |
| Fiches des lieux | `mksitedoc.py` → `sitedoc.json` |
| Ambassades, guide, hôtels, lexiques, légendes | `mkinfo.py` → `site/info.json`, à partir des recherches dans `dl_res/` et `dl_legends/` |
| Lexique kissi | liste vérifiée dans `lang/kissi.json`, fusionnée par `mkinfo.py` ; écoute, adlam, N'ko, cartes et quiz dans `site/lang.js` ; polices sous-ensemble dans `site/fonts/` |
| Récits et culture | `mkculture.py` → `site/culture.json`, à partir des recherches dans `dl_culture/` (frise, figures, faune et flore, fêtes, recettes, musique, nouvelles légendes) ; le rattachement aux localités (villes, sous-préfectures, sommets, sites) et aux régions se fait dans `site/culture.js` |
| Voyage pratique | `site/mkvoyage.py` → `site/voyage.json`, à partir des recherches de `dl_prat/research.json` (textes seulement, sans sources commerciales) ; calculs, liste et bouton SOS dans `site/voyage.js` |
| Photos | `assets_orig/` (originaux) → `assets/` (1 280 px max, JPEG qualité 72) |

## Sources et licences des données

- Cartographie : © contributeurs OpenStreetMap, licence ODbL.
- Limites administratives : geoBoundaries, licence CC BY 3.0 IGO.
- Relief : Terrain Tiles (Mapzen, AWS Open Data), à partir de SRTM et d'autres sources publiques.
- Photos web : Wikimedia Commons, sous licences libres. Auteurs et licences sont dans `credits.json` et affichés sur le site.
- Textes et photos du guide : Office national du tourisme de Guinée (2023).
- Mises à jour 2025-2026 : recherches Perplexity, sources citées sur chaque fiche.
- Kissi : lexique et guide kisiei de Kebasaa (github.com/kebasaa/kisiei-language), licence CC BY-NC 4.0 : usage non commercial, avec attribution.
- Polices Noto Sans Adlam et Noto Sans NKo (Google, projet Noto), licence SIL Open Font License 1.1, intégrées en sous-ensemble.
- Statuts de conservation : Liste rouge de l'UICN, tels que rapportés par les sources citées sur chaque fiche espèce.

## Signalements

Les signalements envoyés depuis les fiches sont stockés dans la base de l'artefact (collection `signalements`, une entrée par visiteur, lisible seulement par l'éditeur). Hors de l'artefact, le formulaire copie la remarque dans le presse-papiers.

## Pistes d'amélioration

Voir [PISTES.md](PISTES.md).
