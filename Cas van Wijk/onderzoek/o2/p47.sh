#!/bin/bash
set -eo pipefail
node o2/p47.cjs
for cost in high x3; do
 for gate in basis eerste portefeuille half goud btc; do
  node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"gate\":\"$gate\",\"cost\":\"$cost\"}"
 done
done
