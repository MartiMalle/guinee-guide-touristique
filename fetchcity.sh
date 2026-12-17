#!/bin/zsh
# Detailed OSM extracts for the 7 regional capitals + country-wide landmarks.
UA="guide-builder/1.0 (static site)"
H='[out:json][timeout:900];'
typeset -A BB
BB[kindia]='(9.99,-12.94,10.12,-12.79)'
BB[boke]='(10.88,-14.37,11.00,-14.23)'
BB[mamou]='(10.32,-12.16,10.43,-12.03)'
BB[labe]='(11.25,-12.36,11.38,-12.21)'
BB[faranah]='(9.98,-10.81,10.10,-10.68)'
BB[kankan]='(10.32,-9.38,10.46,-9.23)'
BB[nzerekore]='(7.69,-8.89,7.82,-8.75)'
POIQ='nwr["amenity"~"^(hospital|clinic|doctors|pharmacy|university|college|school|place_of_worship|marketplace|townhall|courthouse|library|theatre|police|fire_station|ferry_terminal|bus_station|arts_centre|community_centre|fuel|post_office|taxi|bank|cinema)$"]BOX;nwr["healthcare"]BOX;nwr["tourism"~"^(museum|attraction|viewpoint|artwork|hotel|guest_house)$"]BOX;nwr["historic"]BOX;nwr["leisure"~"^(stadium|park)$"]BOX;nwr["natural"~"^(peak|waterfall|cave_entrance)$"]BOX;nwr["waterway"="waterfall"]BOX;nwr["office"="government"]BOX;nwr["railway"~"^(station|halt)$"]BOX;nwr["aeroway"="aerodrome"]BOX;node["highway"~"^(traffic_signals|mini_roundabout)$"]["name"]BOX;node["junction"]["name"]BOX;way["junction"="roundabout"]BOX;nwr["place"="square"]BOX;nwr["man_made"~"^(water_tower|tower|bridge)$"]["name"]BOX;way["bridge"]["name"]BOX;'
fetch() { # name query outfile
  for t in 1 2 3 4 5 6; do
    for ep in https://overpass-api.de/api/interpreter https://overpass.kumi.systems/api/interpreter; do
      curl -s -A "$UA" -m 1500 --data-urlencode "data=$2" $ep -o $3
      if head -c 1 $3 | grep -q '{' && python3 -c "import json;json.load(open('$3'))" 2>/dev/null; then echo "$1 $(wc -c < $3)"; return 0; fi
    done
    sleep 45
  done
  echo "$1 FAILED"
}
for c in kindia boke mamou labe faranah kankan nzerekore; do
  B=${BB[$c]}; D=geo/city/$c; mkdir -p $D
  fetch "$c roads" "${H}way[\"highway\"]${B};out geom qt;" $D/roads.json
  fetch "$c coast" "${H}(way[\"natural\"=\"coastline\"]${B};way[\"place\"~\"^(island|islet)\$\"]${B};);out geom qt;" $D/coast.json
  fetch "$c admin" "${H}(relation[\"boundary\"=\"administrative\"][\"admin_level\"~\"^(8|9|10|11)\$\"]${B};node[\"place\"~\"^(suburb|quarter|neighbourhood|village|hamlet|town|city|island|islet)\$\"]${B};way[\"place\"~\"^(suburb|quarter|neighbourhood)\$\"]${B};);out geom qt;" $D/admin.json
  fetch "$c land" "${H}(way[\"natural\"~\"^(water|wetland|wood|beach|scrub|bare_rock|sand|grassland)\$\"]${B};relation[\"natural\"~\"^(water|wetland|wood)\$\"]${B};way[\"waterway\"~\"^(river|stream|canal|drain|riverbank)\$\"]${B};relation[\"waterway\"=\"riverbank\"]${B};way[\"landuse\"~\"^(forest|cemetery|grass|industrial|port|military|recreation_ground|farmland|meadow|residential|commercial|retail|orchard)\$\"]${B};way[\"leisure\"~\"^(park|stadium|pitch|garden)\$\"]${B};way[\"aeroway\"~\"^(aerodrome|runway|taxiway|apron)\$\"]${B};way[\"railway\"]${B};way[\"route\"=\"ferry\"]${B};way[\"amenity\"=\"marketplace\"]${B};);out geom qt;" $D/land.json
  fetch "$c poi" "${H}(${POIQ//BOX/$B});out center tags qt;" $D/poi.json
done
# Conakry: extra landmarks (pharmacies, schools, fuel, junctions, residential areas)
CB='(9.36,-13.90,9.76,-13.40)'; mkdir -p geo/cky
fetch "cky poi2" "${H}(${POIQ//BOX/$CB});out center tags qt;" geo/cky/poi2.json
fetch "cky land2" "${H}(way[\"landuse\"~\"^(residential|commercial|retail)\$\"]${CB};way[\"amenity\"=\"marketplace\"]${CB};);out geom qt;" geo/cky/land2.json
# country-wide landmarks for the regional maps
A='area["ISO3166-1"="GN"]["admin_level"="2"]->.a;'
fetch "gn poi" "${H}${A}(nwr[\"amenity\"~\"^(hospital|clinic|pharmacy|marketplace|fuel|police|townhall|post_office|bus_station|place_of_worship|school|university|college)\$\"](area.a);nwr[\"healthcare\"~\"^(centre|hospital|clinic|pharmacy)\$\"](area.a);nwr[\"natural\"~\"^(waterfall|cave_entrance)\$\"](area.a);nwr[\"waterway\"=\"waterfall\"](area.a);nwr[\"tourism\"~\"^(viewpoint|attraction|museum)\$\"](area.a);nwr[\"historic\"](area.a);way[\"bridge\"][\"name\"](area.a););out center tags qt;" geo/net/gnpoi.json
