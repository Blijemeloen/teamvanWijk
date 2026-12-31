#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
node pauze189.cjs
run(){
 local cost="$1"
 for stage in main shift keep; do
   node run189.cjs "$cost" "$stage" pause > "run189-pause-$stage-$cost.jsonl"
 done
}
run high &
pid=$!
run x3
wait "$pid"
