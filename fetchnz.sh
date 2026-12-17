#!/bin/zsh
while pgrep -f fetchcorner.sh >/dev/null; do sleep 20; done
UA="guide-builder/1.0 (static site)"
H='[out:json][timeout:900];'
source <(sed -n '/^fetch()/,/^}/p' fetchcity.sh)
fetch "nzerekore roads" "${H}way[\"highway\"](7.69,-8.89,7.82,-8.75);out geom qt;" geo/city/nzerekore/roads.json
