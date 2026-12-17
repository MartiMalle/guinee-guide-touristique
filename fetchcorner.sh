#!/bin/zsh
# Coastline over the whole Grand Conakry frame + the two corners not covered by the other extracts.
UA="guide-builder/1.0 (static site)"
H='[out:json][timeout:900];'
source <(sed -n '/^POIQ=/p;/^fetch()/,/^}/p' fetchcity.sh)
mkdir -p geo/ckyc
F='(9.36,-13.90,9.92,-13.25)'
fetch "full coast" "${H}(way[\"natural\"=\"coastline\"]${F};way[\"place\"~\"^(island|islet)\$\"]${F};);out geom qt;" geo/ckyc/coast.json
for nm in se nw; do
  if [[ $nm == se ]]; then B='(9.36,-13.40,9.58,-13.25)'; else B='(9.76,-13.90,9.92,-13.62)'; fi
  fetch "$nm roads" "${H}way[\"highway\"]${B};out geom qt;" geo/ckyc/roads_$nm.json
  fetch "$nm land" "${H}(way[\"natural\"~\"^(water|wetland|wood|beach|scrub|bare_rock|sand|grassland)\$\"]${B};relation[\"natural\"~\"^(water|wetland|wood)\$\"]${B};way[\"waterway\"~\"^(river|stream|canal|drain|riverbank)\$\"]${B};way[\"landuse\"~\"^(forest|cemetery|grass|industrial|port|military|recreation_ground|farmland|meadow|residential|commercial|retail|orchard)\$\"]${B};way[\"leisure\"~\"^(park|stadium|pitch|garden)\$\"]${B};way[\"amenity\"=\"marketplace\"]${B};);out geom qt;" geo/ckyc/land_$nm.json
  fetch "$nm admin" "${H}(node[\"place\"~\"^(suburb|quarter|neighbourhood|village|hamlet|town|city)\$\"]${B};);out qt;" geo/ckyc/admin_$nm.json
  fetch "$nm poi" "${H}(${POIQ//BOX/$B});out center tags qt;" geo/ckyc/poi_$nm.json
done
echo CORNERDONE
