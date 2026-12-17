#!/bin/zsh
cd /private/tmp/claude-501/s/287293174915/scratchpad/geo/cky
UA="guide-builder/1.0 (static site)"
B='(9.36,-13.90,9.76,-13.40)'
H='[out:json][timeout:600];'
typeset -A Q
Q[roads]="${H}way[\"highway\"]${B};out geom qt;"
Q[coast]="${H}(way[\"natural\"=\"coastline\"]${B};way[\"place\"~\"^(island|islet)\$\"]${B};relation[\"place\"~\"^(island|islet)\$\"]${B};);out geom qt;"
Q[admin]="${H}(relation[\"boundary\"=\"administrative\"][\"admin_level\"~\"^(6|7|8|9|10)\$\"]${B};node[\"place\"~\"^(suburb|quarter|neighbourhood|island|islet|village|hamlet|town|city)\$\"]${B};);out geom qt;"
Q[land]="${H}(way[\"natural\"~\"^(water|wetland|wood|beach|scrub|bare_rock|sand)\$\"]${B};relation[\"natural\"~\"^(water|wetland|wood)\$\"]${B};way[\"waterway\"~\"^(river|stream|canal|drain)\$\"]${B};way[\"landuse\"~\"^(forest|cemetery|grass|industrial|port|military|recreation_ground|farmland|meadow)\$\"]${B};way[\"leisure\"~\"^(park|stadium|pitch|garden)\$\"]${B};way[\"aeroway\"~\"^(aerodrome|runway|taxiway|apron)\$\"]${B};way[\"railway\"]${B};way[\"route\"=\"ferry\"]${B};way[\"man_made\"~\"^(pier|breakwater|groyne)\$\"]${B};);out geom qt;"
Q[poi]="${H}(nwr[\"amenity\"~\"^(hospital|university|college|place_of_worship|marketplace|townhall|courthouse|library|theatre|police|fire_station|ferry_terminal|bus_station|arts_centre|community_centre|prison)\$\"]${B};nwr[\"tourism\"~\"^(museum|attraction|viewpoint|artwork|zoo)\$\"]${B};nwr[\"historic\"]${B};nwr[\"man_made\"=\"lighthouse\"]${B};nwr[\"leisure\"=\"stadium\"]${B};nwr[\"natural\"~\"^(beach|cape|peak)\$\"]${B};nwr[\"office\"=\"government\"]${B};nwr[\"railway\"~\"^(station|halt)\$\"]${B};nwr[\"aeroway\"=\"aerodrome\"]${B};);out center tags qt;"
for k in coast admin land poi roads; do
  for t in 1 2 3 4 5 6; do
    for ep in https://overpass-api.de/api/interpreter https://overpass.kumi.systems/api/interpreter; do
      curl -s -A "$UA" -m 700 --data-urlencode "data=${Q[$k]}" $ep -o $k.json
      head -c 1 $k.json | grep -q '{' && break 2
    done
    sleep 45
  done
  echo "$k $(wc -c < $k.json)"
done
