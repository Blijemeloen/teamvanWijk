#!/bin/bash
set -eo pipefail
for q in false true; do
 node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"through18\":true,\"fixedBudget\":true,\"cap\":3,\"goldOnly\":\"M5\",\"quarterTarget\":$q,\"quarterCap\":$q,\"shadow15\":true}"
done
