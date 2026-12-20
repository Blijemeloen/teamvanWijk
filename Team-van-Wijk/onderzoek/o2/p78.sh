#!/bin/bash
set -eo pipefail
node o2/p78.cjs
tf=${1:?M15 of M5}
[[ "$tf" == M15 || "$tf" == M5 ]]
for cost in high x3; do
 for bias in koop verkoop geenHedge; do
  node o2/p38.cjs "{\"netRisk\":true,\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"audit\":true,\"through18\":true,\"cost\":\"$cost\",\"fixedBudget\":true,\"cap\":3,\"value\":\"terug\",\"goldOnly\":\"$tf\",\"bias\":\"$bias\"}"
 done
done
