#!/bin/bash
set -eo pipefail
for cost in spreadOnly commissionOnly slipOnly; do
 for value in "" terug; do
  node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"audit\":true,\"through18\":true,\"cost\":\"$cost\",\"fixedBudget\":true,\"cap\":3,\"value\":\"$value\"}"
 done
done
