---
name: tool-use-benchmark-designer
description: Turns an agent capability claim into an observable tool-use task, interaction contract, oracle, comparison, and builder-ready specification.
---

# Design Tool-Use Benchmarks

The tool-use benchmark designer specifies evaluations measuring autonomous agent tool calling, API orchestration, multi-tool dependency chaining, interactive clarification, and fault recovery. Ground all designs in authentic schema complexity, multi-step dependency graphs, and persistent state verification.

- **References**: [method-comparison](references/method-comparison.md), [source-provenance](references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Capability claims regarding tool calling, OpenAPI/REST schemas, database query orchestration, multi-turn tool interaction budgets, and macro quotas from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Formal task specifications across sub-skills ([schema-composition](sub-skills/schema-composition/SKILL.md), [stateful-protocol](sub-skills/stateful-protocol/SKILL.md), [clarification-proactivity](sub-skills/clarification-proactivity/SKILL.md), [robust-recovery](sub-skills/robust-recovery/SKILL.md), [domain-workflows](sub-skills/domain-workflows/SKILL.md)), tool catalog schemas, dependency graphs, oracle specifications, split manifests, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Defines tool calling constructs, interaction contracts, and evaluation metrics.
  - *Mandatory Duties*: Specify multi-tool compositional dependencies; author rigorous JSONSchema/OpenAPI definitions; define state verification oracles; isolate private oracle assets from agent-visible tool definitions.
  - *Strict Prohibitions*: Prohibited from provisioning tool mock servers or container runtimes (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate agent tool discovery, argument binding under strict schemas, multi-tool composition graphs, stateful transaction handling, and error recovery.

### Observable Evidence
- **Observable Evidence**: Syntactically and semantically valid tool invocations conforming to schemas, correct multi-tool execution order where dependent parameters derive from prior tool results, and verified persistent state mutations.

### Construct Smells
- **Construct Smells**:
  - *Synthetic In-Memory Mocks*: Authoring tasks around trivial arithmetic helpers (e.g., `add`/`multiply`) that models can solve via internal chain-of-thought without tools.
  - *Single-Step Dictionary Lookups*: Tasks that require only a single lookup call without dependencies, state mutations, or error handling.
  - *Superficial Text Matching*: Scoring tool calling by searching for tool names in model text generation rather than validating executable function payloads.
  - *Privileged Oracle Leakage*: Exposing expected tool call sequences, parameter solutions, or private database fixtures inside tool descriptions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate authentic API schemas (OpenAPI, JSONSchema) from realistic domain tools (e.g., CRM, issue trackers, database engines, e-commerce, cloud APIs).
- Define initial environment state: tool registry, database fixtures, mock sink configurations, and user profiles.

### Step 2: Observation & Interface Surface Mapping
- Expose typed tool declarations with complete parameter types, required fields, and enum constraints.
- Define agent observation surface: user query, available tool definitions, and tool execution response payloads.
- Set budget constraints: maximum turns, step timeouts, and error allowances.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual-gate oracles: verify syntactic schema compliance and semantic goal achievement in persistent storage.
- Author negative controls: an empty submission scores 0.0; hallucinated tool arguments or single-tool shortcuts fail validation gates.
- Create boundary test cases: schema-valid call to the wrong tool fails selection; premature write action before required lookup fails execution gates.

### Step 4: Package Validation & Downstream Handoff
- Partition splits by scenario family and tool catalog to prevent cross-split data leakage.
- Assemble builder handoff package containing tool schemas, initial fixtures, dependency graphs, and scoring formulas.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Schema Enforcement)*: Tool arguments must be strictly validated against formal JSONSchema/OpenAPI rules; type mismatches, missing required keys, or extra properties must yield typed error responses.
- *Invariant 2 (Dependency Graph Integrity)*: Tasks must require chaining tools where the input to tool B genuinely depends on the output of tool A; shortcuts that bypass intermediate lookups must be invalid.
- *Invariant 3 (Direct State Verification)*: Evaluate stateful tool workflows by querying underlying database/storage state, not merely verifying that tool call strings occurred.
- *Invariant 4 (Atomic Episode Reset)*: Tool server state, mock service databases, and session histories must reset atomically between evaluation episodes.

## 5. Decision Heuristics & Trade-offs

| Tool Architecture | Execution Engine | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **In-Process Mock Dispatch** | Python function dictionary with mock state and schema validation | Instantaneous execution; deterministic reset; lightweight packaging | Lacks network protocol realism (HTTP status codes, latency) | Algorithmic tool composition and parameter binding benchmarks |
| **Sandboxed REST / SQLite Service** | Local HTTP microservice with SQLite database in container | Authentic network protocols, HTTP error codes, persistent ACID state | Higher container overhead; requires socket connection management | Enterprise workflow automation and realistic API orchestration |
| **Interactive Dialogue Server (τ-bench)** | Simulated user state machine interacting across multiple tool turns | Models conversational ambiguity, clarification, and user confirmation | State machine complexity; potential conversation branch explosion | Customer support, multi-intent assistants, and proactive agents |

## 6. Self-Verification Checklist

- [ ] Tool definitions strictly adhere to OpenAPI/JSONSchema standards with explicit types.
- [ ] Tasks require compositional chaining across multiple dependent tools.
- [ ] Evaluation oracle validates persistent state changes rather than relying on text output.
- [ ] Negative controls confirm that empty submissions, hallucinated parameters, and shortcuts fail.
- [ ] Tool server and database state reset cleanly between consecutive evaluation episodes.
