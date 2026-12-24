#!/bin/sh
set -eu
TASK_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
BENCHMARK=$(CDPATH= cd -- "$TASK_DIR/../../.." && pwd)
cd "$BENCHMARK"
exec "${PYTHON:-python3}" -m discoverybench run C06 --analysis "$TASK_DIR/boundary/training_loss_as_validation.json" --output "${1:?new output directory required}"
