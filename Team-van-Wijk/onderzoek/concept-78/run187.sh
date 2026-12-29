#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 herstel187.py > local187.json
run(){
 local cost="$1"
 for stage in main shift keep; do
   node herstel187.cjs "$cost" "$stage" resume > "run187-resume-$stage-$cost.jsonl"
 done
}
run high &
pid=$!
run x3
wait "$pid"
