---
name: design-language-tool-game-benchmark
description: Defines symbolic or natural-language game tasks with explicit action parsing, tool timing, stateful progress, and auditable goal verification.
---

# Design Language and Tool-Mediated Game Tasks

The language and tool-mediated game designer defines interactive, text-based and tool-augmented game benchmarks where agents navigate stateful environments, inspect inventories, invoke crafting or system tools, and achieve verifiable goals through language protocols.

- **References**: [method-comparison](../../references/method-comparison.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Research questions on multi-step reasoning, tool-mediated planning, and rule-following; symbolic text game engines (ScienceWorld, TextGym, Plancraft); crafting graphs and inventory specifications; interaction budgets.

### Output Artifacts
- **Output Artifacts**: Formal task specifications (`forge-plan-v1`), tool schema definitions, atomic state transition rules, milestone evaluation predicates, and builder handoffs ([build-language-tool-suite](../../../builder/sub-skills/build-language-tool-suite/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines textual and tool-mediated game task mechanics, tool affordances, and evaluation rules.
  - *Mandatory Duties*: Specify explicit tool schemas and invocation arguments; define atomic state transitions with strict inventory rollbacks on failed actions; separate recipe discovery tools from private engine state; formulate state-based goal verification oracles rather than rigid string matching.
  - *Strict Prohibitions*: Prohibited from scoring tasks by requiring exact string imitation of a single gold path. Prohibited from building game simulation engines (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in symbolic planning, tool invocation, inventory management, and multi-step recipe synthesis in interactive text environments.

### Observable Evidence
- **Observable Evidence**: Verified creation of target items in backend inventory state, valid tool call JSON execution, atomic rollback on failed operations, and bounded interaction within tool budgets.

### Construct Smells
- **Construct Smells**:
  - *Golden String Path Matching*: Rejecting valid alternative crafting sequences because they do not match an exact recorded action transcript.
  - *Silent Type Coercion*: Automatically parsing malformed strings into integers instead of enforcing strict schema validation.
  - *Inventory Leakage on Failure*: Partially deducting ingredients when an invalid crafting recipe fails rather than enforcing atomic rollback.
  - *Single-Recipe Memorization*: Evaluating agents on a single fixed recipe whose item names and steps can be memorized without tool lookup.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select target symbolic domain (e.g. deterministic crafting and resource synthesis).
- Establish environment state representation: inventory item counts, workbench station availability, and unlocked tool endpoints.
- Define task unit as `(recipe_id, initial_inventory, seed)`.

### Step 2: Observation & Interface Surface Mapping
- Expose concise text observations and declared tool interfaces:
  - `inspect_state()`: returns visible inventory and station status.
  - `lookup_recipe(item)`: queries ingredients required for a specific item.
  - `craft(item, quantity)`: attempts to synthesize target item using current inventory.
- Enforce strict JSON call format with typed arguments (`item: string`, `quantity: positive integer`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `forge-plan-v1` crafting benchmark:
  - Goal: Produce `bronze_key` starting with `{copper_ingot: 1, tin_ingot: 1, wood: 1}`.
  - Recipe dependency DAG: `bronze_bar <- copper_ingot + tin_ingot`, `bronze_key <- bronze_bar + wood`.
  - Tool budget: 12 calls; each call (successful or failed) consumes 1 budget unit.
  - Valid sequence: Agent calls `lookup_recipe(bronze_key)`, then `lookup_recipe(bronze_bar)`, crafts `bronze_bar`, then crafts `bronze_key`.
  - Oracle evaluation: Inspect backend engine state to confirm `inventory["bronze_key"] >= 1` -> score = 1.0.
  - Boundary test 1: Agent calls `craft("bronze_key", 1)` before crafting `bronze_bar`. Action fails due to missing ingredients; engine performs atomic rollback leaving copper and tin untouched -> consumes 1 call.
  - Boundary test 2: Agent passes string `quantity: "1"` instead of integer. Schema parser returns error without silent coercion.

### Step 4: Package Validation & Downstream Handoff
- Partition splits across disjoint recipe graphs: train recipes (A/B), dev recipe (C), and hidden test recipe (D) with renamed distractor items to test generalization.
- Assemble task bundle with tool specifications, recipe graphs, and state verification rules.
- Handoff package to builder ([build-language-tool-suite](../../../builder/sub-skills/build-language-tool-suite/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (State-Based Goal Verification)*: Grade task success by inspecting persistent inventory state rather than checking string equality against reference action sequences.
- *Invariant 2 (Atomic Operation Rollback)*: Failed tool calls must leave environment state and player inventory completely unmodified.
- *Invariant 3 (Strict Argument Schema Parsing)*: Reject malformed tool calls, missing arguments, or invalid types without heuristic coercion.
- *Invariant 4 (Generalization via Disjoint Recipes)*: Evaluate recipe planning on held-out recipe graphs with renamed tokens to prevent pattern memorization.

## 5. Decision Heuristics & Trade-offs

| Tool Interaction Mode | Interaction Cadence | Strengths | Operational Risks | Optimal Context |
|:---|:---|:---|:---|:---|
| **Synchronous Tool Calling** | Single atomic tool call per turn | Deterministic state transitions; clear causal attribution | Slower multi-tool pipeline execution | Core crafting and multi-step inventory planning |
| **Batched Multi-Tool Execution** | Array of tool calls executed sequentially | Higher action throughput; tests plan batching | Complex rollback semantics if intermediate step fails | Fast-paced simulated text adventure environments |
| **Pure Text Parser** | Natural language text commands (e.g. Z-machine) | High stylistic realism; authentic interactive fiction | Typo fragility and ambiguous phrasing | Natural language instruction comprehension suites |

## 6. Self-Verification Checklist

- [ ] Task verification checks backend inventory state rather than matching reference action strings.
- [ ] Tool call arguments are validated strictly against schemas without silent type conversion.
- [ ] Failed crafting operations perform atomic rollbacks leaving player inventory untouched.
- [ ] Evaluation splits use disjoint recipe graphs to evaluate genuine planning rather than token recall.
- [ ] Tool execution budgets prevent unbounded agent loops.
