#!/bin/bash
set -eo pipefail
node o2/p86.cjs
tf=${1:?M15 of M5}
[[ "$tf" == M15 || "$tf" == M5 ]]
for cost in high x3; do
 for strength in sterk half; do
  node o2/p38.cjs "{\"netRisk\":true,\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"audit\":true,\"through18\":true,\"cost\":\"$cost\",\"fixedBudget\":true,\"cap\":3,\"value\":\"terug\",\"goldOnly\":\"$tf\",\"strength\":\"$strength\"}"
 done
done
