#!/bin/zsh
# Waits for fetchcity.sh, then: Conakry extension (Dubreka, Coyah) + building footprints.
while pgrep -f fetchcity.sh >/dev/null; do sleep 20; done
UA="guide-builder/1.0 (static site)"
H='[out:json][timeout:900];'
source <(sed -n '/^POIQ=/p;/^fetch()/,/^}/p' fetchcity.sh)
E='(9.58,-13.62,9.92,-13.25)'; D=geo/ckyx; mkdir -p $D
fetch "ext roads" "${H}way[\"highway\"]${E};out geom qt;" $D/roads.json
fetch "ext coast" "${H}(way[\"natural\"=\"coastline\"]${E};way[\"place\"~\"^(island|islet)\$\"]${E};);out geom qt;" $D/coast.json
fetch "ext admin" "${H}(relation[\"boundary\"=\"administrative\"][\"admin_level\"~\"^(6|7|8|9|10|11)\$\"]${E};node[\"place\"~\"^(suburb|quarter|neighbourhood|village|hamlet|town|city|island|islet)\$\"]${E};way[\"place\"~\"^(suburb|quarter|neighbourhood)\$\"]${E};);out geom qt;" $D/admin.json
fetch "ext land" "${H}(way[\"natural\"~\"^(water|wetland|wood|beach|scrub|bare_rock|sand|grassland)\$\"]${E};relation[\"natural\"~\"^(water|wetland|wood)\$\"]${E};way[\"waterway\"~\"^(river|stream|canal|drain|riverbank)\$\"]${E};way[\"landuse\"~\"^(forest|cemetery|grass|industrial|port|military|recreation_ground|farmland|meadow|residential|commercial|retail|orchard)\$\"]${E};way[\"leisure\"~\"^(park|stadium|pitch|garden)\$\"]${E};way[\"aeroway\"]${E};way[\"railway\"]${E};way[\"amenity\"=\"marketplace\"]${E};);out geom qt;" $D/land.json
fetch "ext poi" "${H}(${POIQ//BOX/$E});out center tags qt;" $D/poi.json
mkdir -p geo/bld
i=0
for la in 9.36 9.50 9.64 9.78; do for lo in -13.90 -13.77 -13.64 -13.51 -13.38; do
  la2=$(echo "$la+0.14"|bc); lo2=$(echo "$lo+0.13"|bc); i=$((i+1))
  fetch "bld cky $i" "${H}way[\"building\"](${la},${lo},${la2},${lo2});out skel geom qt;" geo/bld/cky_$i.json
done; done
typeset -A BB
BB[kindia]='(9.99,-12.94,10.12,-12.79)'; BB[boke]='(10.88,-14.37,11.00,-14.23)'; BB[mamou]='(10.32,-12.16,10.43,-12.03)'
BB[labe]='(11.25,-12.36,11.38,-12.21)'; BB[faranah]='(9.98,-10.81,10.10,-10.68)'; BB[kankan]='(10.32,-9.38,10.46,-9.23)'; BB[nzerekore]='(7.69,-8.89,7.82,-8.75)'
for c in kindia boke mamou labe faranah kankan nzerekore; do
  fetch "bld $c" "${H}way[\"building\"]${BB[$c]};out skel geom qt;" geo/bld/$c.json
done
echo ALLDONE
