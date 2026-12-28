#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 filter186.py > local186.json
run(){
 local cost="$1"
 for mode in control block; do
  for stage in main shift keep; do
   node filter186.cjs "$cost" "$stage" "$mode" > "run186-$mode-$stage-$cost.jsonl"
  done
 done
}
run high &
pid=$!
run x3
wait "$pid"
