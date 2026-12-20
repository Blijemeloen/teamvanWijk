#!/bin/bash
set -eo pipefail
for cost in high x3; do
 for tf in M15 M5; do
  node o2/p38.cjs "{\"failed\":\"twee\",\"reentryAudit\":true,\"ledger\":true,\"netRisk\":true,\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"through18\":true,\"cost\":\"$cost\",\"fixedBudget\":true,\"cap\":3,\"value\":\"terug\",\"goldOnly\":\"$tf\"}"
 done
done
