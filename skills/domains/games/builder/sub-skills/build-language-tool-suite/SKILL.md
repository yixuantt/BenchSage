---
name: build-language-tool-game-suite
description: Builds text or tool-mediated game tasks with stable task records, strict adapters, protected state verification, progress scores, and traceable failures.
---

# Build Language and Tool-Mediated Game Suites

The language and tool-mediated game builder implements executable text game environments, strict tool invocation adapters, atomic state transition engines, and protected inventory state evaluators.

- **References**: [repository-patterns](../../references/repository-patterns.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications (`forge-plan-v1`), tool definitions, recipe dependency graphs, initial inventory definitions, turn budgets, and objective state predicates.

### Output Artifacts
- **Output Artifacts**: Executable game runners, tool dispatch adapters, atomic state mutation engines, episode trace logs (`episodes.jsonl`), and builder handoffs ([verify-language-tool-suite](../../../verifier/sub-skills/verify-language-tool-suite/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements runtime environments and tool calling interfaces for textual game benchmarks.
  - *Mandatory Duties*: Freeze immutable task records; parse tool invocation JSON strictly against schemas without coercion; enforce atomic state transitions with complete rollback on failed operations; evaluate goal completion directly from protected engine state; record structured episode traces.
  - *Strict Prohibitions*: Prohibited from coercing argument strings into integers or silently repairing malformed tool calls. Prohibited from deducting crafting materials on failed recipes. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in sequential symbolic reasoning, inventory tracking, tool invocation syntax compliance, and recipe planning.

### Observable Evidence
- **Observable Evidence**: Verified target item counts in protected engine memory, atomic state transitions, schema-compliant tool calls, and complete execution traces.

### Construct Smells
- **Construct Smells**:
  - *Silent Type Coercion*: Automatically parsing string arguments like `"1"` into integers instead of returning schema validation errors.
  - *Partial Resource Deduction*: Decrementing ingredients when a crafting operation fails due to missing secondary resources.
  - *Transcript Matching Gate*: Failing valid alternate crafting plans because they do not match an exact demonstration trajectory.
  - *Timeout-As-Failure Conflation*: Mislabelling episodes that reached call limits as engine crashes rather than truncated episodes.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy symbolic game environment runtime (e.g. ScienceWorld, TextGym, custom crafting engine).
- Freeze task definitions table:
  ```json
  {
    "task_id": "forge-plan-v1/bronze-key/07",
    "initial": {"copper_ingot": 1, "tin_ingot": 1, "wood": 1},
    "station": {"workbench": true},
    "goal": {"bronze_key": 1},
    "max_calls": 12
  }
  ```
- Store reference recipe graphs in protected engine storage, inaccessible to candidate agents.

### Step 2: Observation & Interface Surface Mapping
- Expose standard runner interface:
  ```python
  class ToolGameEnv:
      def reset(self, task_record): ...  # -> observation, info
      def step(self, tool_call): ...      # -> observation, reward, terminated, truncated, info
  ```
- Enforce strict JSON schema validation on tool calls: require valid tool names, correct types, and reject unknown arguments.
- Return structured error dictionaries when calls fail, consuming one turn from the interaction budget.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `forge-plan-v1` crafting implementation:
  - Valid sequence: Agent calls `lookup_recipe("bronze_key")`, `lookup_recipe("bronze_bar")`, `craft("bronze_bar", 1)`, and `craft("bronze_key", 1)`.
  - Atomic transitions: Inventory transitions from `{copper: 1, tin: 1, wood: 1}` -> `{bronze_bar: 1, wood: 1}` -> `{bronze_key: 1}`.
  - Oracle evaluation: Inspects protected inventory; asserts `inventory["bronze_key"] >= 1` -> score = 1.0, calls = 4.
  - Boundary test 1 (Type error): Tool call `{"tool": "craft", "item": "bronze_key", "quantity": "1"}` is rejected with `invalid_argument_type`; inventory remains unchanged, call consumed.
  - Boundary test 2 (Failed craft): Crafting `bronze_key` without `bronze_bar` fails with `missing_prerequisites`; copper and wood remain intact.

### Step 4: Package Validation & Downstream Handoff
- Execute offline unit fixtures verifying atomic rollback on failed crafts, deterministic resets, and strict schema rejections.
- Export episode execution logs (`episodes.jsonl`) and scoring summaries.
- Handoff package to verifier ([verify-language-tool-suite](../../../verifier/sub-skills/verify-language-tool-suite/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Atomic Inventory Transitions)*: Failed operations or schema errors must leave player inventory completely unchanged.
- *Invariant 2 (Strict Non-Coercive Tool Parsing)*: Tool arguments must match declared schemas exactly; never coerce types or repair syntax errors.
- *Invariant 3 (Protected State Verification)*: Evaluate task completion by querying internal engine memory rather than comparing agent text to reference scripts.
- *Invariant 4 (Complete Trace Preservation)*: All tool invocations, raw text responses, and error events must be serialized in episode logs.

## 5. Decision Heuristics & Trade-offs

| Tool Architecture | Execution Model | Determinism | Failure Recovery | Best Applicability |
|:---|:---|:---|:---|:---|
| **Atomic Synchronous Dispatch** | One tool call executed and verified per turn | High; exact state rollback per action | Clear error reason returned per turn | Multi-step crafting and inventory workflows |
| **Pipelined Batch Execution** | Array of tool calls executed sequentially | Medium; requires transaction rollback across batch | Aborts batch on first failure | High-throughput command execution suites |
| **Interactive Terminal REPL** | Stateful text shell with command history | Low; depends on shell environment state | Requires terminal process resets | Complex OS and interactive command evaluations |

## 6. Self-Verification Checklist

- [ ] Tool calls are validated strictly against schemas without type coercion.
- [ ] Failed crafting operations perform atomic rollbacks preserving inventory integrity.
- [ ] Task completion is verified directly against internal engine memory.
- [ ] Reaching turn budgets triggers truncation rather than engine failure.
- [ ] Raw agent text responses and structured execution events are logged for auditability.
