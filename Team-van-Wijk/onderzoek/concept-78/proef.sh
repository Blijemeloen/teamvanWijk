#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
node bescherming.cjs >&2
for cap in 3 3.5 4; do
 node proef.cjs "${1:?high of x3}" "$cap"
done
