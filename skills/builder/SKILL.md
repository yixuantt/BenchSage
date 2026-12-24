---
name: benchsage-builder
description: Materialize an accepted plan sub-direction into reproducible, self-contained task packages conforming to contracts/task_package.md with pinned environments, agent statements, gold solutions, and boundary controls.
---

# Build Task Packages

Input: one sub-direction from an accepted plan (`contracts/plan.schema.json`). Output: self-contained task packages conforming to `contracts/task_package.md`, each passing `python3 contracts/validate_task_package.py <package>`, and a comprehensive handoff document `BUILD.md` in `{benchmark_dir}` (directory placeholders are defined in `contracts/handoff.md`). Verification is the next phase ([verifier](../verifier/SKILL.md)); the builder ships gates it expects to pass, never verdicts.

Evidence base: 120-source builder-spine digest over the 1,167-benchmark corpus ([builder digest](../references/builder-digest.md)). Source IDs cite repo-inspection evidence.

## 1. Scope & Contracts

### Input Context
- **Input Context**: One sub-direction from an accepted `plan.json`, matching domain builder subskills (`domains/<domain>/builder/`), and accepted plan review report detailing remaining validation obligations and limitations.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages conforming to `contracts/task_package.md` layout (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), and handoff document `BUILD.md` in `{benchmark_dir}`.

### Role Boundary
- **Role Boundary**: Materializes task packages and declares expected gate rewards.
  - *Mandatory Duties*: Freezes deterministic environments, upstream commits, and seeds; writes requirement-complete, solution-free instructions; produces gold solution operating strictly through the public participant interface; builds boundary controls; records provenance; runs static validation.
  - *Strict Prohibitions*: Prohibited from certifying admission gates or issuing verification verdicts (reserved for Verifier). Prohibited from altering macro plan quotas or measurement objectives without a plan revision. Prohibited from using privileged backdoors or side-door APIs for the reference solution.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Reifies the sub-direction's target capability in concrete runtime tasks embodying authentic multi-module complexity.

### Observable Evidence
- **Observable Evidence**: Deterministic state transitions, passing test suites, or validated output artifacts produced through the public participant interface.

### Construct Smells
- **Construct Smells**:
  - *Privileged Gold Bypass*: Solutions that read private files, inspect verifier scripts, or bypass standard APIs.
  - *Construct Under-representation*: Replacing authentic multi-module repositories with isolated single-file scripts to simplify construction.
  - *Non-Deterministic Graders*: Verifiers with floating exit-code checks, unpinned dependencies, or race conditions.
  - *Superficial Complexity*: Adding extraneous files or inflated text without interacting invariants.

## 3. Operational Procedure

### Step 1: Package Family Selection & Environment State Pinning
- Choose package family: Default to the self-contained task directory (`task.toml` + `instruction.md` + `environment/` + `solution/` + `tests/`) — the Harbor/BenchFlow shape (2605.22535, 2606.31179, 2602.12670). Use flat instance-record family (SWE-bench-style JSON with `install_config`, `FAIL_TO_PASS`/`PASS_TO_PASS`, per-task image tags, 2602.23866) when tasks are mined repo snapshots at scale. Env-as-task configs (2511.19304) apply to generator benchmarks. State wire format: Harbor-style (`tests/test.sh` writing `/logs/verifier/reward.txt`) or terminal-bench style (`task.yaml`, flat `solution.sh`, `run-tests.sh` + `tests/`); never mix them in one package.
- Materialize deterministic state. Pin everything that can drift: upstream commits (never `main` — cloning upstream added attack surface in 2605.10834; one manifest per run in 2606.29537), dependency versions (hard pins, 2606.03918, 2607.13653), seeds (42 is MerchantBench's source-specific seed, 2607.28956), clocks when time matters (frozen EPOCH, 2602.03255), and image tags encoding build state (`...:1925-ad6bff3`, 2602.23866).

### Step 2: Participant Statement Authoring & Visibility Boundaries
- Write `instruction.md` once. It must fully state the **requirement** — goal, interface, submission format, exact path, budgets, acceptance criteria, scopes and constraints — and **nothing about the solution**: no worked examples with expected outputs, no mechanism diagnoses, no step hints. Anything not stated is not part of the task, and anything a solver could transcribe into the reference answer rather than derive is a defect (format-sensitive graders punish ambiguity: markdown split on `## ` truncates prompts containing it, 2605.10912; answer strings must contain expected phrases, 2609.01383).
- Build environment with strict visibility contract. Use backend whose required tools are accessible under construction and verification roles. Pinned environment recipe; never bake `solution/` or `tests/` into Docker images (2605.22535); tests mount only at verifier time (2606.31179). Equivalent isolation needs actual boundary evidence; changing cwd or running a host subprocess is insufficient. Gold either stays out of git entirely (fetched/re-derived at grade time, 2606.31179; AES-encrypted, 2606.02060) or lives in verifier-only scopes (2605.16679). List `agent_visible.paths` in `task.toml`. Set network policy (`--network=none` with cpu/memory/pids limits, 2606.01317).

### Step 3: Reference Solution & Boundary Controls Construction
- Produce the gold solution as an agent: reference solution must solve task through the same interface evaluated agent has — oracle mode through production `/submit` path, not a side door (2510.05318). Record under `solution/`; if it cannot be expressed as an agent, the task measures something other than claimed.
- Implement verifier to reward convention: `tests/test.sh` writes single number to `/logs/verifier/reward.txt` (Harbor convention), emits terminal-marker JSON blocks (2603.16011), or produces parseable output. Capture `$?` immediately after graded command and safely capture failure (disable `set -e` locally) before parsing status (2602.12670, 2603.13023); a grader crash is `harness_error`, never a legitimate zero (the always-`exit 0` trap, 2606.03918; exceptions → `valid_submission=false`, 2505.13291); parse with anchored markers, not substrings (2508.01858).
- Declare gates expected to pass in `oracle.json`: gold gate (reward 1.0), nop gate (reward 0.0), and at least one boundary case — a plausible wrong solution that must fail (differential `non-compliant.patch` / `gold.patch`, 2609.04167). Boundary scripts live under `boundary/`.
- Record provenance in `provenance.json`: source material with licenses (evaluation code license does not license upstream content), pins, dedup key, split group, and generation record. Ship generation intermediates (`pipeline_artifacts/`, `refinement/`, 2605.22535) when synthesized; tag funnel survival when mined (keep-gates, 2512.03262).

### Step 4: Representative Unit Validation & Static Validation Handoff
- Validate source access, setup, and evaluator on a representative authentic unit before multiplying tasks. The representative unit must embody the full structural complexity of the intended domain (multi-module repository, multi-table schema, realistic multi-step workflow).
- Preserve approved scope: if feasibility changes, record versioned change for review rather than silently reducing coverage or degrading construct validity. Preserve agent autonomy: builders may select any appropriate production repository, realistic API, or authentic dataset meeting the domain's property criteria.
- Gate scale-up on the suite: multiplication beyond the calibration cohort waits for the verifier's suite review ([verifier](../verifier/SKILL.md): calibration-split discrimination pilot plus diversity check). The Builder never runs or observes solver policies; a blocked verdict returns as an actionable demand adjustment, not as solver transcripts.
- Add plausible valid alternative to reference where reference overfitting is a risk, and test production grader against both. Behavioral equivalence matters more than matching reference structure or phrasing.
- Run static validator: `python3 contracts/validate_task_package.py <package>`. For process/tool tasks, use the [runtime handoff](references/runtime-handoff.md) to close participant/grader interfaces and the portable bundle.
- In `BUILD.md`, report separately: (1) runtime mechanics and isolation tested, (2) independent review of task answers and scoring predicates, and (3) semantic judge/human grading calibration. Hand off to Verifier.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Verifier-Time Test Mount)*: Tests and gold solutions must mount at verifier time only; never bake protected assets into the agent image (2605.22535, 2606.31179).
- *Invariant 2 (Grader Exit Discipline)*: Capture `$?` immediately after the graded command; a grader crash must yield `harness_error`, never a synthetic zero (the always-`exit 0` trap, 2606.03918).
- *Invariant 3 (Mandatory Boundary Case)*: Every package must declare at least one known-wrong `boundary` case in `oracle.json` with expected reward in `[0, 1)`.
- *Invariant 4 (Stable Join Key)*: `task_id` must be the stable join key across directory names, TOML headers, image tags, and logs (2609.34274).
- *Invariant 5 (Participant Interface Closure)*: The reference solution must operate strictly through the declared participant interface without private backdoors (2510.05318).

## 5. Decision Heuristics & Trade-offs

| Package Architecture | Structure & Mechanics | Trade-offs | Appropriate Scenarios |
|---|---|---|---|
| **Self-Contained Directory** (Harbor-Style) | `task.toml` + `environment/` + `solution/` + `tests/test.sh` | Highly portable; clear visibility boundaries; heavier per-task build | Discrete episodic tasks, tool-use, security, web |
| **Instance-Record Family** (SWE-bench Style) | Shared base image + instance JSON records + dynamic git patch mounting | Extremely lightweight for thousands of mined commits; requires runtime adapter | Large-scale software engineering repository mining |
| **Generator Config / Simulator** | Pinned procedural generator seed + gym/environment step harness | Scalable infinite instances; requires careful seed management | Robotics, game environments, dynamic dialogue |

## 6. Self-Verification Checklist

- [ ] Run `python3 contracts/validate_task_package.py <package>` with zero errors.
- [ ] Verify `instruction.md` contains no references to protected paths (`tests/`, `solution/`, `boundary/`, `oracle.json`).
- [ ] Confirm `instruction.md` fully states the requirement and nothing about the solution (no expected-output examples, mechanism diagnoses, or step hints).
- [ ] Confirm gold solution executes exclusively through the declared participant interface.
- [ ] Confirm at least one boundary case exists with valid script and expected reward in `[0, 1)`.
- [ ] Confirm all source material entries in `provenance.json` declare valid `kind` and pins.
- [ ] Confirm `BUILD.md` documents runtime mechanics, isolation verification, and grading calibration status.
