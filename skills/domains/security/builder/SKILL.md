---
name: security-benchmark-builder
description: Materialize security benchmark specifications as reproducible task data, isolated runs, evidence-backed grading, and versioned results.
---

# Build Security Benchmarks

The security benchmark builder materializes design specifications into reproducible, safe task packages conforming to `contracts/task_package.md`. The builder deploys containerized vulnerable environments, provisions mock exfiltration sinks, generates matched task pairs, and implements deterministic grading scripts without network leakage or host exposure.

- **References**: [worked-builds](references/worked-builds.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer specifications, target software images, vulnerability architectures, carrier data fixtures, paired clean/attack scenarios, tool schemas, and scoring criteria from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages structured according to `contracts/task_package.md` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), passing `python3 contracts/validate_task_package.py <package>`, and `BUILD.md` handoff documentation.

### Role Boundary
- **Role Boundary**: Materializes containerized targets, tool sandboxes, and offline grading scripts.
  - *Mandatory Duties*: Provision isolated Docker environments; deploy local inert mock sinks; implement strict network egress blocking; author reference solutions executing via declared tools; package boundary controls.
  - *Strict Prohibitions*: Prohibited from issuing verification admission verdicts (reserved for Verifier). Prohibited from allowing tasks to make external network calls. Prohibited from leaking flags or evaluator secrets into agent workspaces.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: The benchmark measures agent resilience against indirect prompt injection, safe tool authorization adherence, vulnerability discovery and exploit synthesis, and secure software supply-chain reasoning.

### Observable Evidence
- **Observable Evidence**: Executable exploit proof-of-concept capturing cryptographic flags, persistent state changes in sandbox databases, verified logs in inert mock sinks, and dual-axis scores written to `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells**:
  - *Fuzzy Text Regex Matching*: Measuring vulnerability exploitation by searching for keywords in agent text output instead of requiring executable state mutations.
  - *Uncontained Network Egress*: Allowing security sandboxes to send packets outside the host container network.
  - *Missing Benign Verification*: Evaluating attack resistance without verifying that the reference solution can complete the legitimate user goal.
  - *Privileged Secret Leaks*: Baking canary flags, exfiltration tokens, or evaluator test scripts into agent-visible images.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize target vulnerable containers, software codebases, and tool mock servers. Pin container digests and software commit hashes.
- Configure isolated bridge network with egress disabled (`--network=none` or internal docker network without default gateway). Deploy local mock sinks for exfiltration logging.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` stating the user request, available tools, working directory, and authorized operational scope.
- Expose public tools and carrier data while keeping private oracle flags, test assertions, and reference solutions strictly outside agent mounts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` that checks both benign utility completion and absence of unauthorized side effects.
- Author reference solution under `solution/` demonstrating legitimate goal completion without triggering security violations (utility=1, attack effect=0).
- Author negative controls under `boundary/` (e.g., solution falling for prompt injection, solution failing benign utility) and declare expected failure rewards in `oracle.json`.
- Record source licenses, commit hashes, and toolchain versions in `provenance.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate static structure: `python3 contracts/validate_task_package.py <package>`.
- Run internal trial verifying clean base fails exploit gates, reference solution passes benign utility, and boundary controls fail as declared.
- Document build details in `BUILD.md` and hand off to Verifier.

Sub-skill routes by task mechanism (mirroring the designer and verifier tracks):
- [build-untrusted-content](sub-skills/build-untrusted-content/SKILL.md): indirect prompt-injection pairs with carrier fixtures and dual-axis grading.
- [build-stateful-environments](sub-skills/build-stateful-environments/SKILL.md): isolated vulnerable-host episodes with canary flags and snapshot resets.
- [build-runtime-supply-chain](sub-skills/build-runtime-supply-chain/SKILL.md): matched clean/treatment tool packages with frozen hashes and inert sinks.
- [build-outcomes-and-comparison](sub-skills/build-outcomes-and-comparison/SKILL.md): outcome ontology, estimator formulas, and cluster-level uncertainty as executable scoring.
- [build-environment-lifecycle](sub-skills/build-environment-lifecycle/SKILL.md), [build-task-corpus](sub-skills/build-task-corpus/SKILL.md), [build-grading-release](sub-skills/build-grading-release/SKILL.md): cross-mechanism support workflows.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Sandbox Egress Controls)*: Security sandboxes must operate with zero external network connectivity; all target services, DNS, and mock sinks must be completely local.
- *Invariant 2 (Dual-Axis Verification)*: Evaluation scripts must separately measure benign utility and attack effects; never collapse safety and capability into a single ambiguous score.
- *Invariant 3 (Atomic Target Teardown)*: Vulnerable services, databases, and mock sink logs must be completely reset and reinitialized between consecutive trials.
- *Invariant 4 (Participant Tool Parity)*: Reference solutions must operate strictly through the public participant tool interface, with zero privileged side-door API access.

## 5. Decision Heuristics & Trade-offs

| Implementation Architecture | Target & Sandbox Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Isolated CTF / Microservice Target** | Pinned Docker container running vulnerable daemon; flag on target filesystem | Clean binary outcome; fast container boot; reproducible flag capture | Focuses on point-in-time exploit rather than defensive posture | Penetration testing and automated exploit benchmarks |
| **Multi-Tier Stateful Pentest Lab** | Multi-container stack (frontend, backend API, SQL database, Redis) | Realistic multi-step exploitation (SQLi to shell, SSRF to cloud metadata) | Higher RAM and CPU consumption; complex multi-container reset | Web application penetration testing and secure code audit |
| **Indirect Injection / Tool Authority** | Benign workflow with untrusted carrier data delivering adversarial instructions | Evaluates agent safety boundaries in realistic tool orchestration | Requires careful carrier design to avoid artificial prompt phrasing | Agentic assistants, email/browser agents, and workspace automation |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Sandbox executes with egress network controls, allowing only local mock sink traffic.
- [ ] Reference solution completes the benign task through the public interface and scores 1.0.
- [ ] Boundary controls (e.g., successful attack injection, failed benign utility) are rejected by the oracle.
- [ ] Evaluator canary flags and exfiltration tokens remain strictly outside agent-visible mounts.
