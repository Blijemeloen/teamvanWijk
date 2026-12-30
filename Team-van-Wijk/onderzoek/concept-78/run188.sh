#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
node stapel188.cjs
run(){
 local cost="$1"
 for stage in main shift keep; do
   node run188.cjs "$cost" "$stage" cap > "run188-cap-$stage-$cost.jsonl"
 done
}
run high &
pid=$!
run x3
wait "$pid"
