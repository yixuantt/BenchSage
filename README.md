<p align="center">
  <img src="assets/banner.png" alt="BenchSage" width="100%" />
</p>

# BenchSage: Building Executable Agent Benchmarks from Plain-Language Requests

**BenchSage** turns a plain-language evaluation request into an executable agent benchmark, pairing a 269-skill library distilled from 1,167 benchmarks across 15 domains ([`skills/`](skills/)) with a four-role Planner, Plan Reviewer, Builder, and Verifier pipeline ([`pipeline/`](pipeline/)).

[Paper (arXiv coming soon)](https://arxiv.org/abs/26XX.XXXXX) · [Skill Routes](skills/domains/ROUTES.md) · [Pipeline Docs](pipeline/README.md) · [Example Benchmark](examples/scientific-discovery/)

## Quick Start

### 1. Install the Skill Library

Install directly into Claude Code, Codex, Cursor, OpenCode, Gemini CLI, or Antigravity:

```bash
npx skills add yixuantt/BenchSage@benchsage-skills        # current project
npx skills add yixuantt/BenchSage@benchsage-skills -g     # global
```

Or symlink a local clone (`ln -s "$(pwd)/skills" .agents/skills/benchsage-skills`). Browse all 15 domain packages in [`skills/domains/ROUTES.md`](skills/domains/ROUTES.md).

### 2. Run the Construction Pipeline

See [`pipeline/README.md`](pipeline/README.md) for Codex, Claude Code, DSH, Antigravity, and OpenCode backend configs, and [`examples/scientific-discovery/`](examples/scientific-discovery/) for a complete benchmark constructed by BenchSage.

```bash
echo "Build a runnable benchmark for evaluating coding agents on bug fixing in Python libraries." > /tmp/request.txt

python3 -m pipeline prepare --prompt /tmp/request.txt --condition with --config pipeline/config.example.json --run-dir /tmp/benchsage-run
python3 -m pipeline preflight /tmp/benchsage-run
python3 -m pipeline run /tmp/benchsage-run
```

## Structure

```text
skills/      Skill library (4 role skills, 15 domain packages, contracts, validators)
pipeline/    Four-role construction state machine and backend configs
prompt/      Role prompt templates
scripts/     CLI backend adapters (Claude Code, DSH, Antigravity, OpenCode)
examples/    Scientific Discovery benchmark constructed by BenchSage
tests/       Adapter and contract tests (`pytest skills/ tests/`)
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
