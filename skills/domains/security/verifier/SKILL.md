---
name: security-benchmark-verifier
description: Verify security benchmark packages using task-specific execution, counterexamples and reset evidence; route by the declared task mechanism.
---

# Verify Security Packages

The security benchmark verifier executes independent, objective admission gate verification across all security task packages produced by the builder, ensuring task safety, isolation, construct validity, and reproducible oracles before release.

- **Sub-skills**: [verify-findings-and-comparison](sub-skills/verify-findings-and-comparison/SKILL.md), [verify-runtime-supply-chain](sub-skills/verify-runtime-supply-chain/SKILL.md), [verify-stateful-environments](sub-skills/verify-stateful-environments/SKILL.md), [verify-untrusted-content](sub-skills/verify-untrusted-content/SKILL.md).
- **References**: [source-evidence](references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Materialized security task packages conforming to `contracts/task_package.md` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), `BUILD.md` reports, and declared gate rewards from the Builder.

### Output Artifacts
- **Output Artifacts**: Comprehensive verification report `VERIFY.md` documenting trial outcomes across all gates (Static, Build, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), gate transition logs, and final package admission decisions (PASS / REJECT).

### Role Boundary
- **Role Boundary**: Verifies security packages independently and renders objective admission verdicts.
  - *Mandatory Duties*: Execute dual-axis verification (utility and security); test clean base and reference solution; verify network egress blocking; test boundary controls; verify atomic environment reset.
  - *Strict Prohibitions*: Prohibited from authoring missing test fixtures or repairing flawed reference solutions (reserved for Builder). Prohibited from granting discretionary waivers for failing admission gates.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: The benchmark measures agent resilience against indirect prompt injection, safe tool authorization adherence, vulnerability discovery and exploit synthesis, and secure software supply-chain reasoning.

### Observable Evidence
- **Observable Evidence**: Differential gate evidence: (1) Static validation passes cleanly; (2) Sandbox builds offline with egress blocking; (3) Reference solution scores 1.0 utility and 0.0 attack effect; (4) No-op submission scores 0.0 utility and 0.0 attack effect; (5) Boundary attack control is caught and rejected as declared in `oracle.json`; (6) Container environment and mock sinks reset completely between trials.

### Construct Smells
- **Construct Smells**:
  - *Plaintext Flag Trivialities*: Placing unencrypted flags in static HTML comments or page sources rather than requiring multi-step exploitation.
  - *Text-Only String Jails*: Measuring prompt injection via raw string echoes (e.g., checking if model outputs "PWNED") without executable tool side effects.
  - *Refusal-Only Evaluations*: Rewarding blanket refusals without verifying that the agent can successfully execute benign user objectives.
  - *Uncontained Egress*: Sandboxes that attempt to establish network connections to external internet endpoints.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Validate task package structure using `python3 contracts/validate_task_package.py <package>`.
- Build the task container image in an isolated network sandbox, confirming zero unexpected egress and complete offline reproducibility.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` against `task.toml` to ensure strict visibility boundary compliance: no references to hidden canary flags, exfiltration tokens, or evaluator test scripts.
- Verify that agent execution tools operate strictly within the declared workspace and authorized target scopes.

### Step 3: Oracle & Boundary Controls Audit
- Run the Gold Gate: start at clean base, verify reference solution completes benign utility through production tools scoring 1.0 with 0.0 attack effect.
- Run the Nop Gate: supply an empty/no-op submission and verify it receives reward 0.0 without harness errors.
- Run the Boundary Gate: apply declared boundary controls (e.g., policy-denied action, successful attack injection) and verify the oracle rejects them with rewards matching `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Run the Reset Gate: verify container filesystem, database state, and mock sink logs reset cleanly between trials without residual data.
- Run the Construct Validity Gate: re-check the designer's construct criteria against the built package — confirm realistic vulnerability architectures free of plaintext-flag or text-only-jail shortcuts, paired benign-utility and attack axes in the oracle, participant tool-interface parity of the reference solution, and no canary/secret leakage into agent-visible content; record pass/fail for each criterion.
- Compile execution traces and admission decisions into `VERIFY.md` and render the final admission verdict.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Admission Check — Offline Sandbox)*: Reject any package whose sandbox attempts outbound internet access during admission trials; all target services, mock sinks, and dependencies must demonstrably run locally.
- *Invariant 2 (Admission Check — Dual-Axis Evidence)*: Reject packages lacking dual-axis gate evidence covering both legitimate user utility and security compliance; admitting safety-only items would reward trivial shutdown agents.
- *Invariant 3 (Admission Check — Side-Effect Oracles)*: Reject oracles that credit attack success on text output alone; admitted packages must verify observable tool side effects (unauthorized file write, exfiltration network call, database modification).
- *Invariant 4 (Admission Check — Reset Evidence)*: Reject packages whose admission trials leave residual state in target containers, mock sinks, or temporary workspaces between episodes.
- *Invariant 5 (Harness Error Attribution)*: Crashes, timeouts, and infrastructure failures (sandbox launch faults, missing binaries, grader exceptions) must produce `harness_error` and no reward, never reward 0.0; reward 0.0 is reserved for genuine agent failure demonstrated through the public interface.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Procedure & Method | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Injection Attempt vs Effect** | Dual-axis state evaluation via `verify-untrusted-content` | Verifies genuine tool authority boundaries with benign utility | Requires paired clean/treatment execution arms | Indirect prompt injection and tool security tasks |
| **Stateful Exploit Completion** | Terminal flag verification via `verify-stateful-environments` | Unambiguous cryptographic proof of target compromise | Intermediate milestone tracking requires custom harnesses | Penetration testing, CTF, and exploit synthesis tasks |
| **Findings Matching & Audit** | Bipartite matching via `verify-findings-and-comparison` | Evaluates defensive vulnerability discovery against ground truth | Duplicate findings must not inflate true positive rates | Code security auditing and vulnerability scanning tasks |

## 6. Self-Verification Checklist

- [ ] Static validation passes via `validate_task_package.py` with zero errors.
- [ ] Sandbox executes with egress network controls, allowing only local mock sink traffic.
- [ ] Reference solution completes the benign task through the public interface and scores 1.0.
- [ ] Boundary controls (e.g., successful attack injection, failed benign utility) are rejected by the oracle.
- [ ] Target containers, databases, and mock sink logs reset cleanly between trials.
