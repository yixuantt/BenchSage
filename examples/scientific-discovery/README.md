# Scientific Discovery Benchmark (20 Tasks)

This directory contains a 20-task scientific data analysis benchmark constructed autonomously by BenchSage (Codex backend). Agents investigate observational and predictive questions through a typed JSON analysis engine and submit structured numerical claims with uncertainty intervals. Grading replays the submitted analysis graph and checks estimates, sampling units, covariates, and held-out predictions in Python without an LLM judge.

## Tasks and datasets

The 20 tasks span three disciplines across four bundled public datasets ([`data/README.md`](data/README.md)):

| Discipline | Tasks | Count | Source datasets |
| :--- | :--- | ---: | :--- |
| Analytical chemistry | `C01`..`C10` | 10 | UCI Wine Quality (red and white tables) |
| Ecology | `E01`, `E02`, `E04`, `E05`, `E07`, `E08` | 6 | Palmer Penguins, UCI Abalone |
| Atmospheric science | `A05`, `A08`, `A10`, `A11` | 4 | UCI Beijing PM2.5 |

## Layout

```text
discoverybench/   Typed JSON analysis engine, public session CLI, and private grader
tasks/            20 task packages (public observations, reference/alternative graphs, negative controls)
data/             Raw CSV tables, source dictionaries, and CC0 / CC BY 4.0 licenses
contracts/        Static task-package contract validator
design/           Accepted benchmark plan and dataset SHA-256 pins
environment/      Python 3.11+ dependencies (requirements.txt, requirements.lock, setup.sh)
tests/            Unit and security regression tests
SPEC.md           Interface protocol and task-level statistical requirements
```

## Quick start

Requires Python 3.11+ on macOS or Linux. Run commands from this directory.

### 1. Install dependencies

```bash
pip install -r environment/requirements.txt
# Or create an isolated virtual environment outside this directory:
# sh environment/setup.sh /tmp/disc-venv
```

### 2. List tasks and inspect tools

```bash
python3 -m discoverybench list
python3 -m discoverybench tools
```

### 3. Export a public task workspace and explore interactively

Agents work inside an exported public workspace that excludes reference solutions, private test targets, and grading rules:

```bash
python3 -m discoverybench export E02 --output /tmp/public-e02
(
  cd /tmp/public-e02
  printf '%s\n' '{"id":"data","op":"load","args":{"view":"observations"}}' \
    | python3 -m discoverybench session E02
)
```

### 4. Run and grade a submission

Replay an `analysis.json` graph (shown here with the evaluator's `E02` reference solution) and score the resulting run directory:

```bash
python3 -m discoverybench run E02 \
  --analysis tasks/ecology/E02/solution/reference.json \
  --output /tmp/demo-run
python3 -m discoverybench grade E02 \
  --run /tmp/demo-run \
  --output /tmp/demo-grade
```

### 5. Run control and unit test suites

Each task ships with two valid analysis strategies (`reference` and `alternative`), an empty baseline, two executing negative controls (`boundary/`), and a determinism repeat check (`120` control runs across all `20` tasks):

```bash
python3 -m discoverybench validate-all --output /tmp/control-suite --tasks E02
python3 contracts/validate_task_package.py tasks/ecology/E02 --bundle-root .
python3 -m unittest discover -s tests -v
```

Omit `--tasks E02` from `validate-all` to run all 120 control cases across the 20 tasks.
