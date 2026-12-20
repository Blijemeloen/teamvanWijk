#!/bin/bash
set -eo pipefail
node o2/p52.cjs
for cost in high x3; do
 for mode in '' long short both; do
  node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"audit\":true,\"through18\":true,\"cost\":\"$cost\",\"fixedBudget\":true,\"cap\":3,\"peaks\":true,\"retest\":\"$mode\"}"
 done
done
