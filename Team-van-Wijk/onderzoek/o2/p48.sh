#!/bin/bash
set -eo pipefail
node o2/p48.cjs
for cost in high x3; do
 for mode in 0 '"vorig"' 1 3 6; do
  node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"coverage\":$mode,\"cost\":\"$cost\"}"
 done
done
