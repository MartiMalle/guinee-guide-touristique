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
UA="guide-builder/1.0 (static site)"
fetch "nzerekore roads" "[out:json][timeout:900];way[\"highway\"](7.69,-8.89,7.82,-8.75);out geom qt;" geo/city/nzerekore/roads.json
