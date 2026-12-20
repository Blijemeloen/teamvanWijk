#!/bin/bash
set -eo pipefail
for tf in M15 M5; do
 for cost in high x3; do
  for value in terug ""; do
   if [[ $cost == high && -z $value ]]; then continue; fi # zie p54
   node o2/p38.cjs "{\"D\":90,\"strictDays\":true,\"ef\":60,\"eg\":0.5,\"audit\":true,\"through18\":true,\"cost\":\"$cost\",\"fixedBudget\":true,\"cap\":3,\"value\":\"$value\",\"goldOnly\":\"$tf\"}"
  done
 done
done
