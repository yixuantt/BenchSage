# BenchSage Construction Pipeline

`pipeline/` runs the four-role benchmark construction state machine: **Planner**, **Plan Reviewer**, **Builder**, and **Verifier**. Each role runs in its own persisted agent session across two feedback loops (plan review before construction, and execution-based verification after construction).

```mermaid
flowchart LR
    U["User request"] --> P["Planner"]
    P -->|"Proposed plan"| R["Plan Reviewer"]
    R -->|"Revise"| P
    R -->|"Accept"| B["Builder"]
    B -->|"Candidate benchmark"| V["Verifier"]
    V -->|"Revise"| B
    V -->|"Accept"| D["Frozen deliverable"]
```

## CLI Workflow

Requires Python 3.11+ on macOS or Linux (standard library only). Keep run directories outside Git checkouts so agent sessions do not inherit repository context.

```bash
# 1. Freeze inputs without making model calls
python3 -m pipeline prepare \
  --prompt /path/outside-repo/request.txt \
  --condition with \
  --config pipeline/config.codex.json \
  --run-dir /path/outside-repo/my-run

# 2. Check host and per-role tool availability (0 model calls)
python3 -m pipeline preflight /path/outside-repo/my-run

# 3. Execute or resume the four-role pipeline
python3 -m pipeline run /path/outside-repo/my-run
python3 -m pipeline status /path/outside-repo/my-run
```

Other subcommands:
- `python3 -m pipeline run RUN_DIR --retry`: resume after fixing a `blocked` dependency or `harness_error`.
- `python3 -m pipeline stop RUN_DIR`: request a clean stop of the active turn.
- `python3 -m pipeline finalize-report RUN_DIR`: publish a saved Verifier acceptance if report archival was interrupted.
- `python3 -m pipeline docker-cleanup RUN_DIR`: remove Docker resources owned by the isolated Codex broker for `RUN_DIR`.

Exit codes: `0` accepted, `2` harness/protocol error, `3` dependency blocker, `4` build refinement limit, `5` stage turn limit, `6` plan refinement limit, `130` paused.

## Skill Conditions and Role Prompts

- Role prompt templates live in [`../prompt/roles/`](../prompt/roles/) (`planner.md`, `plan_reviewer.md`, `builder.md`, `verifier.md`).
- `--condition with` (default) snapshots [`../skills/`](../skills/) into `RUN_DIR/inputs/skills` and instructs each role to load its corresponding role skill (`planner/`, `plan-reviewer/`, `builder/`, `verifier/`) and route domain subskills through `domains/ROUTES.md`.
- `--condition without` omits the skill library while keeping identical role prompts, tools, and budgets (used for the `BenchSage (w/o Skill)` ablation).

## Configuration

| Key | Default | Description |
| --- | --- | --- |
| `backend` | `"codex"` | `"codex"` (native Codex CLI backend) or `"command"` (JSON stdin/stdout adapter) |
| `command` | `["codex"]` | Executable argv; repo-relative script paths (such as `"scripts/claude_adapter.py"`) resolve automatically |
| `preflight_command` | `null` | Optional probe runner argv (`--preflight`) for `"command"` backends |
| `model` | `null` | Model identifier passed to the backend (overridable per role via `roles.<role>.model`) |
| `reasoning_effort` | `null` | Optional effort level (overridable per role via `roles.<role>.reasoning_effort`) |
| `max_plan_refinements` | `12` | Maximum review-and-revise rounds in the planning loop after the initial pass |
| `max_refinements` | `12` | Maximum verify-and-repair rounds in the building loop after the initial pass |
| `max_turns_per_stage` | `6` | Maximum continuation turns within a single Planner or Builder stage |
| `turn_timeout_seconds` | `3600` | Per-turn process timeout in seconds |
| `codex_isolation` | `true` | Enforce isolated `CODEX_HOME`, disabled host skill discovery, and scoped permissions (`codex` backend) |
| `agent_network` | `false` | Permit public network/web search inside isolated Codex turns |
| `docker_broker` | `true` (macOS) | Provide a role-scoped Docker CLI subset without exposing the host Docker socket (`codex` backend) |

## Shipped Backends

| Config | Framework | Required CLI & Credentials |
| --- | --- | --- |
| `pipeline/config.example.json` | [Codex CLI](https://github.com/openai/codex) (starter) | `codex` on `PATH` (`codex login`); uses your default Codex model with `docker_broker: false` for quick local setup |
| `pipeline/config.codex.json` | [Codex CLI](https://github.com/openai/codex) (paper) | `codex` on `PATH` + running Docker engine (`docker_broker: true`); pins `gpt-6.1-sol` |
| `pipeline/config.claude.json` | [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (`scripts/claude_adapter.py`) | `claude` on `PATH` + `ANTHROPIC_API_KEY` (or `CLAUDE_CODE_OAUTH_TOKEN` from `claude setup-token`) in environment or `.env` |
| `pipeline/config.dsh.json` | DeepSeek Harness (`scripts/dsh_adapter.py`) | `dsh` on `PATH` (uses existing `dsh` login or `DEEPSEEK_API_KEY` in environment / `.env`) |
| `pipeline/config.antigravity.json` | Antigravity CLI (`scripts/antigravity_adapter.py`) | `agy` on `PATH` (signed in); runs `--disable-slash-commands --json-schema` (optional `AGY_ADAPTER_PROXY`) |
| `pipeline/config.opencode.json` | [OpenCode](https://opencode.ai/) (`scripts/opencode_adapter.py`) | `opencode` on `PATH`; set `"model": "provider/model"` in config or `OPENCODE_ADAPTER_MODEL` |

## Custom Command Adapters

Any agent framework can plug into `"backend": "command"`. For each turn, the controller launches `command` in the role workspace with one JSON request on `stdin` (`protocol_version: 1`, `role`, `cwd`, `prompt`, `schema`, `session_id`, `session_file`, `turn_dir`, `model`, `reasoning_effort`, `options`). The adapter persists `{"session_id": "..."}` to `session_file`, resumes that session when `session_id` is non-null, and writes a single JSON object `{"session_id": "...", "result": {...}, "usage": [...]}` to `stdout`.

## Run Directory Layout

```text
RUN_DIR/
  inputs/                  Frozen request, role prompts, schemas, config, and skills snapshot
  metadata.json            SHA-256 fingerprints for request, controller, and skill snapshot
  state.json               Current phase, round counters, role session IDs, and status
  events.jsonl             Append-only state transition log
  workspaces/              Mutable per-role working directories (planner, plan_reviewer, builder, verifier)
  turns/                   Raw per-turn request, stdout/stderr logs, response, and token usage
  frozen/                  Content-addressed snapshots of plans, reviews, candidates, and verification reports
  result.json              Terminal verdict and pointer to the accepted frozen benchmark
```
