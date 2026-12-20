#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
for cost in high x3; do node proef.cjs "$cost" 3.5 gaps; done
