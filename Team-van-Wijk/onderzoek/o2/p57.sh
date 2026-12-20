#!/bin/bash
set -eo pipefail
for cost in high x3; do
 for threshold in 0.5 0.75; do
  node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"audit\":true,\"through18\":true,\"cost\":\"$cost\",\"fixedBudget\":true,\"cap\":3,\"lock\":$threshold}"
 done
done
