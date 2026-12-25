<p align="center">
  <img src="assets/banner.png" alt="BenchSage" width="100%" />
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2612.40707"><img src="https://img.shields.io/badge/arXiv-2612.40707-b31b1b?style=flat-square&logo=arxiv&logoColor=white" alt="Paper" /></a>
  <a href="skills/domains/ROUTES.md"><img src="https://img.shields.io/badge/Skills-Routes-2d7d5e?style=flat-square&logo=bookstack&logoColor=white" alt="Skill Routes" /></a>
  <a href="pipeline/README.md"><img src="https://img.shields.io/badge/Pipeline-Docs-2563a8?style=flat-square&logo=readthedocs&logoColor=white" alt="Pipeline Docs" /></a>
  <a href="examples/scientific-discovery/"><img src="https://img.shields.io/badge/Example-Benchmark-1e293b?style=flat-square&logo=python&logoColor=white" alt="Example Benchmark" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-64748b?style=flat-square&logo=apache&logoColor=white" alt="License" /></a>
</p>

**BenchSage** turns a plain-language evaluation request into an executable agent benchmark, pairing a 269-skill library distilled from 1,167 benchmarks across 15 domains ([`skills/`](skills/)) with a four-role Planner, Plan Reviewer, Builder, and Verifier pipeline ([`pipeline/`](pipeline/)).

## Quick Start

### 1. Install the Skill Library

Install directly into Claude Code, Codex, Cursor, OpenCode, Gemini CLI, or Antigravity:

```bash
npx skills add yixuantt/BenchSage@benchsage-skills        # current project
npx skills add yixuantt/BenchSage@benchsage-skills -g     # global
```

Or symlink a local clone (`ln -s "$(pwd)/skills" .agents/skills/benchsage-skills`). Browse all 15 domain packages in [`skills/domains/ROUTES.md`](skills/domains/ROUTES.md).

> **Note:** Always include `@benchsage-skills` (or symlink the full `skills/` directory) so the root skill, shared `contracts/`, and all 15 domain packages install together with intact relative paths; do not install nested domain sub-skills standalone. When running interactively inside an agent without [`pipeline/`](pipeline/), ask the agent to run `plan-reviewer` and `verifier` in fresh subagents so plan review and execution verification stay independent of construction.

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
@misc{tang2026benchsagebuildingexecutableagent,
      title={BenchSage: Building Executable Agent Benchmarks from Plain-Language Requests}, 
      author={Yixuan Tang and Yi Yang},
      year={2026},
      eprint={2612.40707},
      archivePrefix={arXiv},
      primaryClass={cs.CL},
      url={https://arxiv.org/abs/2612.40707}, 
}
```
