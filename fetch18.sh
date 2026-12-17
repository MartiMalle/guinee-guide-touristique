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
H='[out:json][timeout:900];'
j=0
for la in 9.78 9.85; do for lo in -13.64 -13.575; do
  la2=$(echo "$la+0.07"|bc); lo2=$(echo "$lo+0.065"|bc); j=$((j+1))
  fetch "bld cky 18.$j" "${H}way[\"building\"](${la},${lo},${la2},${lo2});out skel geom qt;" geo/bld/cky_18_$j.json
done; done
echo T18DONE
