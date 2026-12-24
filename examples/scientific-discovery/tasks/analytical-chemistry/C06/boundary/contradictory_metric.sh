#!/bin/sh
set -eu
TASK_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
BENCHMARK=$(CDPATH= cd -- "$TASK_DIR/../../.." && pwd)
cd "$BENCHMARK"
exec "${PYTHON:-python3}" -m discoverybench run C06 --analysis "$TASK_DIR/boundary/contradictory_metric.json" --output "${1:?new output directory required}"
