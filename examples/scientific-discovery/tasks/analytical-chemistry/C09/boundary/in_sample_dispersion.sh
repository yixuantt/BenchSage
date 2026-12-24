#!/bin/sh
set -eu
TASK_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
BENCHMARK=$(CDPATH= cd -- "$TASK_DIR/../../.." && pwd)
cd "$BENCHMARK"
exec "${PYTHON:-python3}" -m discoverybench run C09 --analysis "$TASK_DIR/boundary/in_sample_dispersion.json" --output "${1:?new output directory required}"
