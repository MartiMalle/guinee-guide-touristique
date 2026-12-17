# Guinée — La perle de l'Afrique de l'Ouest

Site touristique premium sur la Guinée, en un seul fichier HTML autonome (`guinee.html`, environ 16 Mo). Il fonctionne hors ligne : images, cartes et données sont intégrées au fichier.

Il est construit à partir du *Guide touristique de la Guinée 2023* de l'Office national du tourisme, enrichi et mis à jour en décembre 2026.

## Contenu

- Les quatre régions naturelles et 174 lieux documentés, avec fiches, photos, légendes, traditions orales et faits marquants.
- Carte nationale et cartes détaillées des 4 régions : préfectures, sous-préfectures, villages, hameaux, routes selon leur revêtement, pistes, rail, bacs, aéroports et repères.
- Plans de 8 villes, rue par rue : Grand Conakry (avec les îles de Loos, Dubréka et Coyah), Kindia, Boké, Mamou, Labé, Faranah, Kankan et N'Zérékoré. Ils montrent les quartiers, environ 600 000 bâtiments et les lieux publics.
- Découpage administratif après la réforme du 20 août 2026 : 9 régions administratives et Conakry, 44 préfectures.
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
| Plans des villes | `mkcity.py <ville>` → `city/<ville>.json` et `city/<ville>.bld` |
| Fiches des lieux | `mksitedoc.py` → `sitedoc.json` |
| Ambassades, guide, hôtels, lexiques, légendes | `mkinfo.py` → `site/info.json`, à partir des recherches dans `dl_res/` et `dl_legends/` |
| Photos | `assets_orig/` (originaux) → `assets/` (1 280 px max, JPEG qualité 72) |

## Sources et licences des données

- Cartographie : © contributeurs OpenStreetMap, licence ODbL.
- Limites administratives : geoBoundaries, licence CC BY 3.0 IGO.
- Photos web : Wikimedia Commons, sous licences libres. Auteurs et licences sont dans `credits.json` et affichés sur le site.
- Textes et photos du guide : Office national du tourisme de Guinée (2023).
- Mises à jour 2025-2026 : recherches Perplexity, sources citées sur chaque fiche.

## Pistes d'amélioration

Voir [PISTES.md](PISTES.md).
