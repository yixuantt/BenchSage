<p align="center">
  <img src="assets/banner.png" alt="BenchSage" width="100%" />
</p>

# BenchSage: Building Executable Agent Benchmarks from Plain-Language Requests

Official repository for **BenchSage**, an autonomous pipeline that turns a plain-language request into an executable agent benchmark. BenchSage pairs 269 reusable skills distilled from 1,167 benchmark papers and repositories across 15 domains ([`skills/`](skills/)) with a four-role Planner, Plan Reviewer, Builder, and Verifier runtime ([`pipeline/`](pipeline/)).

- Paper: [arXiv (coming soon)](https://arxiv.org/abs/26XX.XXXXX)
- Example constructed benchmark: [`examples/scientific-discovery/`](examples/scientific-discovery/) (20 runnable tasks across 3 disciplines)

## Structure

```text
skills/                 Benchmark-construction skill library (269 SKILL.md files)
  SKILL.md              Library entrypoint and construct-validity rules
  planner/              Planner role skill
  plan-reviewer/        Plan Reviewer role skill
  builder/              Builder role skill
  verifier/             Verifier role skill
  domains/              15 domain packages (designer / builder / verifier) + ROUTES.md
  contracts/            Plan/package schemas, task-package spec, and static validators
  references/           Role-level evidence digests from the 1,167-source corpus
pipeline/               Four-role benchmark construction state machine and backend configs
prompt/                 Role prompt templates (planner, plan_reviewer, builder, verifier)
scripts/                CLI backend adapters (Claude Code, DSH, Antigravity, OpenCode)
examples/               Complete 20-task Scientific Discovery benchmark built by BenchSage
tests/                  Offline unit tests for the CLI backend adapters
```

## Quick Start

### 1. Inspect & Run an Example Constructed Benchmark

[`examples/scientific-discovery/`](examples/scientific-discovery/) contains a full 20-task benchmark constructed by BenchSage across Analytical Chemistry, Ecology, and Atmospheric Science (pure Python, no Docker required), including task prompts, datasets, deterministic graders, reference analyses, and negative controls. For a minimal single-task package skeleton, see [`skills/contracts/examples/skeleton-package/`](skills/contracts/examples/skeleton-package/).

### 2. Construct a New Benchmark (`pipeline/`)

Prepare a run directory outside any Git checkout, run environment probes, and launch the four-role loop (`config.example.json` uses your logged-in Codex CLI default model without requiring Docker; see [`pipeline/README.md`](pipeline/README.md) for Claude Code, DSH, Antigravity, OpenCode, and paper reproduction configs):

```bash
echo "Build a runnable benchmark with 10 tasks for evaluating coding agents on bug fixing in real Python libraries." > /tmp/request.txt

python3 -m pipeline prepare \
  --prompt /tmp/request.txt \
  --condition with \
  --config pipeline/config.example.json \
  --run-dir /tmp/benchsage-run

python3 -m pipeline preflight /tmp/benchsage-run
python3 -m pipeline run /tmp/benchsage-run
```

When the Verifier accepts the build, `/tmp/benchsage-run/result.json` records the path to the finished, frozen benchmark under `/tmp/benchsage-run/frozen/candidates/round-<N>/benchmark/`.

### 3. Use the Skill Library Standalone (`skills/`)

To use the 269 skills directly inside Claude Code, Codex, Cursor, or OpenCode without running `pipeline/`, symlink `skills/` into your agent's skills directory:

```bash
ln -s "$(pwd)/skills" .agents/skills/benchsage   # or .claude/skills/benchsage
```

Then prompt your agent to follow the top-level skill entrypoint:

```text
Use benchsage-skills (starting at SKILL.md and domains/ROUTES.md) to plan, review,
build, and verify a 5-task executable benchmark for <your evaluation goal>.
```

Click any domain below to open its Design entrypoint (each links its method sub-skills and `source-provenance` map), or open [`skills/domains/ROUTES.md`](skills/domains/ROUTES.md) for direct Design / Build / Verify links:

| | | |
| :--- | :--- | :--- |
| [browser](skills/domains/browser/designer/SKILL.md) | [clinical](skills/domains/clinical/designer/SKILL.md) | [games](skills/domains/games/designer/SKILL.md) |
| [gui](skills/domains/gui/designer/SKILL.md) | [markets](skills/domains/markets/designer/SKILL.md) | [memory-dialogue](skills/domains/memory-dialogue/designer/SKILL.md) |
| [multimodal](skills/domains/multimodal/designer/SKILL.md) | [research](skills/domains/research/designer/SKILL.md) | [robotics](skills/domains/robotics/designer/SKILL.md) |
| [scientific-computing](skills/domains/scientific-computing/designer/SKILL.md) | [security](skills/domains/security/designer/SKILL.md) | [software-engineering](skills/domains/software-engineering/designer/SKILL.md) |
| [tool-use](skills/domains/tool-use/designer/SKILL.md) | [web-search](skills/domains/web-search/designer/SKILL.md) | [workplace-artifacts](skills/domains/workplace-artifacts/designer/SKILL.md) |

### 4. Validate Contracts & Tests

`pipeline/` uses only the Python 3.11+ standard library. Running the skill contract linter and test suite additionally requires `pyyaml` and `pytest` (`pip install pyyaml pytest`):

```bash
python3 skills/contracts/lint_skills.py
python3 skills/contracts/validate_task_package.py skills/contracts/examples/skeleton-package
pytest skills/ tests/
```

## Citation

```bibtex
@misc{tang2026benchsage,
  title={BenchSage: Building Executable Agent Benchmarks from Plain-Language Requests},
  author={Yixuan Tang and Yi Yang},
  year={2026},
  eprint={26XX.XXXXX},
  archivePrefix={arXiv},
  primaryClass={cs.AI},
  url={https://arxiv.org/abs/26XX.XXXXX}
}
```
