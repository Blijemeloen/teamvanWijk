#!/bin/bash
set -eo pipefail
for tf in M15 M5; do
 for mode in '' short; do
  node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"audit\":true,\"through18\":true,\"cost\":\"high\",\"fixedBudget\":true,\"cap\":3,\"peaks\":true,\"retest\":\"$mode\",\"goldOnly\":\"$tf\"}"
 done
done
