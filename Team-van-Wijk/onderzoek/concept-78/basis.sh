#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../../../Cas van Wijk/onderzoek"
for cost in high x3; do
 node o2/p38.cjs "{\"fixedBudget\":true,\"netRisk\":true,\"cap\":3,\"r\":1,\"r2\":0.8,\"ef\":60,\"eg\":0.5,\"shCap\":6.428571428571429,\"D\":90,\"audit\":true,\"through18\":true,\"strictDays\":true,\"cost\":\"$cost\"}"
done
