#!/bin/bash
# haal.sh <uitmap> <pad> ... : bestanden uit de openbare dataset, overslaan als al compleet
U=$1; shift; mkdir -p "$U"
B=https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/main
haal(){ f="$1/$(basename "$2")"; [ -s "$f" ] && return; curl -sS -L -f -m 900 --retry 4 --retry-delay 3 -A research-client -o "$f.deel" "$3/$2" && mv "$f.deel" "$f" || echo "MIST $2"; }
export -f haal
printf '%s\n' "$@" | xargs -P 8 -I{} bash -c 'haal "$0" "{}" "$1"' "$U" "$B"
