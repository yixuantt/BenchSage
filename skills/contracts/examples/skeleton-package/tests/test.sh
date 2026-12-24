#!/usr/bin/env bash
# Grader test runner capturing execution and recording reward
set -uo pipefail

mkdir -p /logs/verifier
# Execute evaluation and write single reward (1.0 or 0.0) or details
echo 0 > /logs/verifier/reward.txt
exit 0
