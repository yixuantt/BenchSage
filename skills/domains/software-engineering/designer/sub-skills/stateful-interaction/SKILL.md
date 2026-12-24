---
name: design-stateful-software-interaction-benchmark
description: Design multi-step agent tasks over persistent application or tool state with explicit actions, resets, terminal conditions, intent coverage, and state-based or rubric scoring.
---

# Design Stateful Software Interaction Tasks

Stateful software interaction tasks evaluate an agent's capability to execute multi-turn operational sequences over persistent application, database, and system state where each action alters environment preconditions and terminal success depends on cumulative state mutations.

- **References**: [stateful-worked-design](../../references/stateful-worked-design.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Application architecture specifications, database schemas, API contracts, user personas, scenario trajectories, operational constraints, and multi-turn execution limits.

### Output Artifacts
- **Output Artifacts**: Formal task scenario definitions including initial state fixtures, action schemas, goal predicate specifications, terminal conditions, error injection configurations, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Specifies multi-turn interaction protocols, persistent state schemas, and terminal success predicates.
  - *Mandatory Duties*: Define episodic lifecycle (reset, observe, step, terminate); author formal state assertions over final environment snapshots; specify recovery requirements for intermittent or transient errors.
  - *Strict Prohibitions*: Prohibited from implementing runtime server processes or mocking backends (reserved for Builder). Prohibited from certifying execution outcomes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate multi-step planning, state tracking across tool interactions, error recovery, idempotency handling, and goal achievement in complex software applications.

### Observable Evidence
- **Observable Evidence**: Persistent state deltas verifying that declared entities and relationships exist in databases/stores, ordered event logs matching required protocols, and absence of prohibited side effects.

### Construct Smells
- **Construct Smells**:
  - *Ephemeral Toast Verification*: Relying on agent conversational text or UI messages rather than querying the underlying persistent database state.
  - *Single-Turn Deceptions*: Presenting a single complex prompt that can be solved with one batch call rather than requiring sequential stateful dependencies.
  - *Order-Insensitive Evaluations*: Tasks where actions can be executed in arbitrary order without state dependency validation.
  - *Unchecked Side Effects*: Allowing agents to achieve goals by executing destructive operations, leaking private data, or violating authorization boundaries.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Author or adapt application domain schemas (e.g., project management, customer portal, database administration).
- Define immutable initial state fixtures (JSON, SQLite dump, configuration manifests).

### Step 2: Observation & Interface Surface Mapping
- Define typed tool interfaces: action names, parameter schemas, return formats, and error codes.
- Establish visibility boundaries: agent observes public schema and operational responses; private evaluation predicates remain hidden.
- Set budget caps: maximum action turns, step limits, and wall-clock timeouts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Formulate goal predicates as formal boolean expressions over final database/application state (e.g., entity created with correct attributes, proper foreign key associations).
- Specify critical constraints (e.g., data privacy flags, non-deletion of existing records) where violation causes immediate task failure regardless of partial completion.
- Design negative controls: no-op interaction (scores 0.0), actions with stale version tokens (must trigger recovery), and duplicate operations (must preserve idempotency).

### Step 4: Package Validation & Downstream Handoff
- Verify reference trace achieves 100% predicate satisfaction and leaves environment in a clean, consistent state.
- Package scenario specifications, initial state dumps, and predicate rules for builder handoff.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Direct State Inspection)*: Evaluate task completion by directly querying persistent storage; never rely on agent-authored claims or self-reported success logs.
- *Invariant 2 (Critical Predicate Gating)*: Critical safety and privacy predicates must gate overall task success; partial goal achievement cannot offset security or privacy breaches.
- *Invariant 3 (Atomic Episode Reset)*: State must be restored from an immutable snapshot before each evaluation episode, preventing side effects from leaking across trials.
- *Invariant 4 (Idempotent Action Semantics)*: Repeated API calls with identical arguments must not create duplicate records or leave corrupted partial state.

## 5. Decision Heuristics & Trade-offs

| Stateful Paradigm | Core Mechanism | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Local SQLite / Microservice Mock** | Lightweight local services running ephemeral databases in containers | Fast startup, deterministic state reset, zero network cost | Limited fidelity compared to full enterprise systems | API orchestration and workflow automation benchmarks |
| **Full Production Stack (AppWorld / SaaS)** | Spin up complete multi-tier web applications and database containers | Maximum realism, authentic network protocols and UI layers | Higher memory and startup overhead; container orchestration complexity | End-to-end autonomous agent evaluation |
| **Simulated State Machine (Gym/CLI)** | In-process state transition engine with typed step/observe loops | Extremely fast, infinite scalability, programmatic fault injection | May not capture real-world distributed systems failure modes | Algorithmic planning and interactive recovery benchmarks |

## 6. Self-Verification Checklist

- [ ] Initial state fixture is immutable and cryptographically hashed.
- [ ] Evaluation oracles directly query persistent storage entities rather than text logs.
- [ ] Critical constraints (security, privacy, non-corruption) are explicitly defined as hard failure gates.
- [ ] Reset procedure cleanly restores initial state without residual processes or files.
- [ ] Reference trajectory executes within turn limits and satisfies all goal predicates.
