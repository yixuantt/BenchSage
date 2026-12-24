# Scientific Discovery Benchmark

A scientific data analysis benchmark constructed autonomously by BenchSage. Agents investigate observational and predictive questions through a typed JSON analysis engine and submit structured numerical claims with uncertainty intervals; grading replays the submitted analysis graph and checks estimates, sampling units, covariates, and held-out predictions in Python without an LLM judge.

## Tasks and Datasets

Tasks span three disciplines across four bundled public datasets ([`data/README.md`](data/README.md)):

| Discipline | Tasks | Count | Source datasets |
| :--- | :--- | ---: | :--- |
| Analytical chemistry | `C01`..`C10` | 10 | UCI Wine Quality (red and white tables) |
| Ecology | `E01`, `E02`, `E04`, `E05`, `E07`, `E08` | 6 | Palmer Penguins, UCI Abalone |
| Atmospheric science | `A05`, `A08`, `A10`, `A11` | 4 | UCI Beijing PM2.5 |

## Layout

```text
discoverybench/   Typed JSON analysis engine, public session CLI, and private grader
tasks/            Task packages (public observations, reference graphs, negative controls)
data/             Raw CSV tables, source dictionaries, and CC0 / CC BY 4.0 licenses
contracts/        Static task-package contract validator
design/           Accepted benchmark plan and dataset SHA-256 pins
environment/      Python 3.11+ dependencies (requirements.txt, requirements.lock, setup.sh)
tests/            Unit and security regression tests
SPEC.md           Interface protocol and task-level statistical requirements
```

## Quick Start

Requires Python 3.11+ on macOS or Linux. Run commands from this directory:

```bash
pip install -r environment/requirements.txt

# List tasks and available operations
python3 -m discoverybench list
python3 -m discoverybench tools

# Export a public task workspace (excludes solutions and private grading rules)
python3 -m discoverybench export E02 --output /tmp/public-e02
(cd /tmp/public-e02 && printf '%s\n' '{"id":"data","op":"load","args":{"view":"observations"}}' | python3 -m discoverybench session E02)

# Replay an analysis graph and grade the run
python3 -m discoverybench run E02 --analysis tasks/ecology/E02/solution/reference.json --output /tmp/demo-run
python3 -m discoverybench grade E02 --run /tmp/demo-run --output /tmp/demo-grade

# Run reference/negative controls and unit tests (omit --tasks E02 to run the full suite)
python3 -m discoverybench validate-all --output /tmp/control-suite --tasks E02
python3 -m unittest discover -s tests -v
```
