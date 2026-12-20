#!/bin/bash
set -eo pipefail
tmp=$(mktemp -d)
trap 'rm -f "$tmp"/{M15,M5,target,cap,both}.jsonl; rmdir "$tmp"' EXIT
for mode in M15 M5 target cap both; do
 tf=M5
 if [[ $mode == M15 ]]; then tf=M15; fi
 q=false; k=false
 if [[ $mode == target || $mode == both ]]; then q=true; fi
 if [[ $mode == cap || $mode == both ]]; then k=true; fi
 node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"trace\":true,\"through18\":true,\"fixedBudget\":true,\"cap\":3,\"goldOnly\":\"$tf\",\"quarterTarget\":$q,\"quarterCap\":$k}" > "$tmp/$mode.jsonl"
 tail -1 "$tmp/$mode.jsonl"
done
node o2/p56.cjs "$tmp"
