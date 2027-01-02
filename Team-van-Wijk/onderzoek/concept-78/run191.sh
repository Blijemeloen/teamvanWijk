#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
node grens191.cjs
run(){
 local cost="$1"
 for stage in main shift keep; do
   node run191.cjs "$cost" "$stage" half > "run191-half-$stage-$cost.jsonl"
 done
}
node run191.cjs high main base | cmp - run190-half-main-high.jsonl
run high &
pid=$!
run x3
wait "$pid"
