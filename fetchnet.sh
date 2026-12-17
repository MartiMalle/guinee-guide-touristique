#!/bin/zsh
UA="guide-builder/1.0 (static site)"
A='[out:json][timeout:600];area["ISO3166-1"="GN"]["admin_level"="2"]->.a;'
typeset -A Q
Q[major]="${A}way[\"highway\"~\"^(motorway|trunk|primary|secondary|tertiary)(_link)?\$\"](area.a);out geom qt;"
Q[minor]="${A}way[\"highway\"~\"^(unclassified|track)\$\"](area.a);out geom qt;"
Q[path]="${A}way[\"highway\"~\"^(path|footway|bridleway)\$\"](area.a);out geom qt;"
Q[rail]="${A}(way[\"railway\"~\"^(rail|narrow_gauge|disused|abandoned|construction|preserved|light_rail)\$\"](area.a);way[\"route\"=\"ferry\"](area.a););out geom qt;"
Q[poi]="${A}(nwr[\"aeroway\"~\"^(aerodrome|airstrip)\$\"](area.a);nwr[\"railway\"~\"^(station|halt)\$\"](area.a);nwr[\"harbour\"](area.a);nwr[\"landuse\"=\"port\"](area.a);nwr[\"amenity\"=\"ferry_terminal\"](area.a);nwr[\"amenity\"=\"bus_station\"](area.a););out center tags qt;"
for k in rail poi major minor path; do
  for t in 1 2 3 4 5; do
    for ep in https://overpass-api.de/api/interpreter https://overpass.kumi.systems/api/interpreter; do
      curl -s -A "$UA" -m 700 --data-urlencode "data=${Q[$k]}" $ep -o $k.json
      head -c 1 $k.json | grep -q '{' && break 2
    done
    sleep 60
  done
  echo "$k $(wc -c < $k.json)"
done
