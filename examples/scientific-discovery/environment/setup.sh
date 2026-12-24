#!/bin/sh
# Create a Python 3.11+ virtual environment outside the benchmark directory.
set -eu
if [ "$#" -eq 1 ]; then
  PYTHON_BIN="${PYTHON:-python3}"
  VENV_DIR="$1"
elif [ "$#" -eq 2 ]; then
  PYTHON_BIN="$1"
  VENV_DIR="$2"
else
  echo 'Usage: sh environment/setup.sh [python3] /path/to/new/venv' >&2
  exit 2
fi
BASE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
"$PYTHON_BIN" -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ required"'
"$PYTHON_BIN" -m venv "$VENV_DIR"
"$VENV_DIR/bin/python" -m pip install -r "$BASE/requirements.txt"
"$VENV_DIR/bin/python" -m pip check
