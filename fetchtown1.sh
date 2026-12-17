#!/bin/zsh
# Detailed OSM extracts for one prefecture town (piste 3): ./fetchtown1.sh <key>. Valid files already downloaded are kept.
UA="guide-builder/1.0 (static site)"
H='[out:json][timeout:900];'
POIQ='nwr["amenity"~"^(hospital|clinic|doctors|pharmacy|university|college|school|place_of_worship|marketplace|townhall|courthouse|library|theatre|police|fire_station|ferry_terminal|bus_station|arts_centre|community_centre|fuel|post_office|taxi|bank|cinema)$"]BOX;nwr["healthcare"]BOX;nwr["tourism"~"^(museum|attraction|viewpoint|artwork|hotel|guest_house)$"]BOX;nwr["historic"]BOX;nwr["leisure"~"^(stadium|park)$"]BOX;nwr["natural"~"^(peak|waterfall|cave_entrance)$"]BOX;nwr["waterway"="waterfall"]BOX;nwr["office"="government"]BOX;nwr["railway"~"^(station|halt)$"]BOX;nwr["aeroway"="aerodrome"]BOX;node["highway"~"^(traffic_signals|mini_roundabout)$"]["name"]BOX;node["junction"]["name"]BOX;way["junction"="roundabout"]BOX;nwr["place"="square"]BOX;nwr["man_made"~"^(water_tower|tower|bridge)$"]["name"]BOX;way["bridge"]["name"]BOX;'
fetch() { # name query outfile
  if [ -s $3 ] && python3 -c "import json,sys;json.load(open(sys.argv[1]))" $3 2>/dev/null; then echo "$1 cached"; return 0; fi
  for t in 1 2 3 4 5 6; do
    for ep in https://overpass-api.de/api/interpreter https://overpass.kumi.systems/api/interpreter; do
      curl -s -A "$UA" -m 900 --data-urlencode "data=$2" $ep -o $3
      if head -c 1 $3 | grep -q '{' && python3 -c "import json,sys;json.load(open(sys.argv[1]))" $3 2>/dev/null; then echo "$1 $(wc -c < $3)"; return 0; fi
    done
    sleep 30
  done
  rm -f $3; echo "$1 FAILED"
}
typeset -A BB
BB[dalaba]='(10.636,-12.317,10.746,-12.187)'
BB[pita]='(11.002,-12.460,11.111,-12.330)'
BB[siguiri]='(11.364,-9.240,11.474,-9.110)'
BB[macenta]='(8.491,-9.533,8.601,-9.403)'
BB[beyla]='(8.635,-8.713,8.745,-8.583)'
BB[kissidougou]='(9.137,-10.163,9.247,-10.033)'
BB[gueckedou]='(8.507,-10.198,8.617,-10.068)'
BB[dabola]='(10.687,-11.171,10.797,-11.042)'
BB[kouroussa]='(10.596,-9.946,10.706,-9.816)'
BB[kamsar]='(10.609,-14.648,10.719,-14.518)'
BB[fria]='(10.308,-13.646,10.418,-13.516)'
BB[telimele]='(10.847,-13.098,10.957,-12.968)'
c=$1; B=${BB[$c]}; D=geo/city/$c; mkdir -p $D geo/bld
fetch "$c roads" "${H}way[\"highway\"]${B};out geom qt;" $D/roads.json
fetch "$c coast" "${H}(way[\"natural\"=\"coastline\"]${B};way[\"place\"~\"^(island|islet)\$\"]${B};);out geom qt;" $D/coast.json
fetch "$c admin" "${H}(relation[\"boundary\"=\"administrative\"][\"admin_level\"~\"^(8|9|10|11)\$\"]${B};node[\"place\"~\"^(suburb|quarter|neighbourhood|village|hamlet|town|city|island|islet)\$\"]${B};way[\"place\"~\"^(suburb|quarter|neighbourhood)\$\"]${B};);out geom${B} qt;" $D/admin.json
fetch "$c land" "${H}(way[\"natural\"~\"^(water|wetland|wood|beach|scrub|bare_rock|sand|grassland)\$\"]${B};relation[\"natural\"~\"^(water|wetland|wood)\$\"]${B};way[\"waterway\"~\"^(river|stream|canal|drain|riverbank)\$\"]${B};relation[\"waterway\"=\"riverbank\"]${B};way[\"landuse\"~\"^(forest|cemetery|grass|industrial|port|military|recreation_ground|farmland|meadow|residential|commercial|retail|orchard)\$\"]${B};way[\"leisure\"~\"^(park|stadium|pitch|garden)\$\"]${B};way[\"aeroway\"~\"^(aerodrome|runway|taxiway|apron)\$\"]${B};way[\"railway\"]${B};way[\"route\"=\"ferry\"]${B};way[\"amenity\"=\"marketplace\"]${B};);out geom qt;" $D/land.json
fetch "$c poi" "${H}(${POIQ//BOX/$B});out center tags qt;" $D/poi.json
fetch "bld $c" "${H}way[\"building\"]${B};out skel geom qt;" geo/bld/$c.json
echo "$c TOWNDONE"
