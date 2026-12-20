#!/bin/bash
set -eo pipefail
node o2/p63.cjs
for cost in high x3; do
 for patient in 0.25 0.5; do
  node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"audit\":true,\"through18\":true,\"cost\":\"$cost\",\"fixedBudget\":true,\"cap\":3,\"patient\":$patient}"
 done
done
