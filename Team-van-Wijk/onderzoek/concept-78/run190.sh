#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
node herstart190.cjs
run(){
 local cost="$1"
 for stage in main shift keep; do
   node run190.cjs "$cost" "$stage" half > "run190-half-$stage-$cost.jsonl"
 done
}
node run190.cjs high main base | cmp - keten135-high.jsonl
run high &
pid=$!
run x3
wait "$pid"
