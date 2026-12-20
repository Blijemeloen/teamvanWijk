#!/bin/bash
set -eo pipefail
node o2/p49.cjs
for cost in high x3; do
 for mode in kort lang beide kort2; do
  node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"reject\":\"$mode\",\"cost\":\"$cost\"}"
 done
done
