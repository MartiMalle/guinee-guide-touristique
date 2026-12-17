#!/bin/zsh
cd /private/tmp/claude-501/s/287293174915/scratchpad/geo/net
UA="guide-builder/1.0 (static site)"
A='[out:json][timeout:900];area["ISO3166-1"="GN"]["admin_level"="2"]->.a;'
typeset -A Q
Q[unc]="${A}way[\"highway\"=\"unclassified\"](area.a);out geom qt;"
Q[trk1]="${A}way[\"highway\"=\"track\"](area.a)(7.0,-15.3,12.9,-12.4);out geom qt;"
Q[trk2]="${A}way[\"highway\"=\"track\"](area.a)(7.0,-12.4,12.9,-10.2);out geom qt;"
Q[trk3]="${A}way[\"highway\"=\"track\"](area.a)(7.0,-10.2,12.9,-7.5);out geom qt;"
for k in unc trk1 trk2 trk3; do
  for t in 1 2 3 4 5 6; do
    for ep in https://overpass-api.de/api/interpreter https://overpass.kumi.systems/api/interpreter; do
      curl -s -A "$UA" -m 1500 --data-urlencode "data=${Q[$k]}" $ep -o $k.json
      if head -c 1 $k.json | grep -q '{' && python3 -c "import json,sys;json.load(open('$k.json'))" 2>/dev/null; then echo "$k $(wc -c < $k.json)"; continue 3; fi
    done
    sleep 45
  done
  echo "$k FAILED"
done
