---
name: interactive-workflows-design
description: Specifies reproducible benchmark episodes for agents that act through GUIs, browsers, tools, terminals, or stateful workplace services.
---

# Design Interactive-Workflow Tasks

Interactive-workflow tasks evaluate an agent's capability to operate complex workplace applications, navigate stateful user interfaces, orchestrate multi-tool workflows, recover from intermediate operational faults, and effect durable changes across business systems. Intermediate actions, safety adherence, and procedural fidelity matter alongside final outcomes.

- **References**: [interactive-worked-design](../../references/interactive-worked-design.md), [evidence-boundaries](../../references/evidence-boundaries.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Capability claims, target workplace software stacks (e.g., ticket systems, ERP databases, accounting tools, command-line utilities), initial seeded workspaces, tool schemas, turn/time budgets, and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Declarative scenario specifications, initial state manifests, tool and API schemas, observation contracts, state transition rules, trace schemas, safety policy constraints, and builder handoff documentation for [build-interactive-environment-and-trace](../../../builder/sub-skills/build-interactive-environment-and-trace/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines scenario dynamics, interaction protocols, and evaluation criteria.
  - *Mandatory Duties*: Specify explicit initial states, observation surfaces, and allowed actions; separate checkpoint progress from final state success; formulate independent safety violation penalties; define health check and reset semantics.
  - *Strict Prohibitions*: Prohibited from provisioning virtual machines, building container images, or implementing API endpoints (reserved for Builder). Prohibited from running verification trials or certifying gate passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate multi-step tool orchestration, stateful error recovery, environment exploration, and policy-compliant execution in workplace application environments.

### Observable Evidence
- **Observable Evidence**: Verified mutations in persistent backend storage (databases, file trees, ledger states), valid tool call traces adhering to JSON schemas, absence of policy violations, and deterministic success across declared workflow checkpoints.

### Construct Smells
- **Construct Smells**:
  - *Final-File-Only Grading*: Evaluating an interactive workflow solely on a generated summary file without verifying that intermediate operational changes occurred in the target application.
  - *Ungrounded In-Memory Stubs*: Mocking entire enterprise environments with simple in-memory key-value dictionaries that ignore network latency, schema constraints, and realistic error responses.
  - *Ignored Side-Effect Violations*: Awarding full credit to agents that achieve task goals while executing prohibited actions (e.g., deleting audit logs or bypassing permission boundaries).
  - *Infra Error Conflation*: Scoring environment timeouts, service startup crashes, or network glitches as zero-score agent task failures.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select target workplace services, CLI tools, or web application environments (e.g., issue trackers, ERP sandboxes, database engines). Pin runtime versions and container configurations.
- Prepare immutable seed datasets (e.g., pre-populated ticket databases, invoice queues, audit trails).

### Step 2: Observation & Interface Surface Mapping
- Define turn-by-turn observation surfaces: UI screenshots, accessibility trees, terminal stdout/stderr, or structured API JSON responses.
- Define allowable action primitives: shell commands, HTTP requests, UI clicks/typing, or database queries. Specify rate limits, timeouts, and permission boundaries.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual-track evaluation oracles:
  - Durable state checks: verify database tables, files, and service configs reach target end-state configurations.
  - Trace checks: inspect tool calling sequences for safety compliance, correct parameter bindings, and absence of redundant looping.
- Author negative controls: an agent taking zero actions (no-op) must fail; an agent executing actions out of sequence or violating security boundaries must be intercepted.

### Step 4: Package Validation & Downstream Handoff
- Validate scenario definitions against `contracts/task_package.md` specifications.
- Hand off scenario definitions, seed data digests, tool schemas, and checkpoint grading criteria to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Atomic Workspace Reset)*: Interactive environments must support deterministic, complete state reset between trials. Residual database rows, cached session tokens, or uncommitted files must not leak across episodes.
- *Invariant 2 (Dual State and Process Scoring)*: Final deliverable correctness must be decoupled from procedural checkpoints. Achieving the end state without necessary investigative steps (e.g., guessing values without inspecting source logs) indicates shortcut paths.
- *Invariant 3 (Explicit Safety Partitioning)*: Safety violations (unauthorized deletions, privilege escalation attempts) must be tracked on an independent scoring axis and apply deterministic penalties rather than silent failure masking.
- *Invariant 4 (Infrastructure Failure Attribution)*: Service startup timeouts, docker network disconnects, and unhandled harness exceptions must be classified as `harness_error`, never penalized as agent failure.

## 5. Decision Heuristics & Trade-offs

| Environment Paradigm | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Headless Container Sandboxes** | Run local microservices and databases inside isolated Docker containers | Fast initialization, deterministic state reset, reproducible offline testing | Lacks desktop GUI application realism | CLI tools, REST API workflows, enterprise database management |
| **Full Virtual Machine Snapshots** | Run guest operating systems with desktop GUIs and window managers (QEMU/KVM) | High ecological validity for full-desktop workplace interactions | High compute/memory overhead; snapshot save/restore latency | Multi-window desktop apps, complex spreadsheet GUIs, proprietary suites |
| **Seeded Mock Service Sandboxes** | Run specialized Python/Node mock daemons simulating enterprise cloud APIs | Lightweight, highly controllable fault injection, zero external network dependency | May not model subtle API protocol quirks or concurrency limits | Cloud service integration, webhook automation, incident response |

## 6. Self-Verification Checklist

- [ ] Scenario specification defines explicit initial states, tool schemas, and interaction bounds.
- [ ] Evaluation criteria separate durable state checks from procedural trace analysis.
- [ ] Safety violations are tracked on an independent axis with explicit penalty formulas.
- [ ] Health check and reset commands reliably restore the environment to its initial digest.
- [ ] Negative controls (no-op agent, forbidden action injection) confirm grader sensitivity.
