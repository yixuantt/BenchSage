---
name: design-stateful-browser-tasks
description: Design multi-step browser tasks over resettable web applications with explicit state observations, actions, and final-state verifiers.
---

# Design Resettable Stateful Site Tasks

The stateful site task designer specifies complex, multi-step browser benchmarks requiring autonomous agents to navigate real web applications, manage authentication, fill multi-page forms, and enact persistent database mutations.

- **References**: [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Dynamic web application schemas, seed database fixtures, user intent templates, authentication profiles, and execution constraints.

### Output Artifacts
- **Output Artifacts**: Multi-step stateful task specifications (`SS-01`), database seed declarations, pre/post state predicates, Playwright action schemas, and builder handoffs ([build-stateful-sites](../../../builder/sub-skills/build-stateful-sites/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines stateful web tasks, postcondition contracts, and verification predicates.
  - *Mandatory Duties*: Ground tasks in multi-page web applications with authentic backend state (e.g., e-commerce, CRM, Git portals); specify deterministic seed fixtures; require post-interaction browser reload or direct DB verification; define negative controls.
  - *Strict Prohibitions*: Prohibited from implementing docker containers or writing database reset scripts (reserved for Builder). Prohibited from running verification trials or granting state check waivers (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate agent multi-step planning, form filling, cross-page navigation, session handling, and durable state mutation in web applications.

### Observable Evidence
- **Observable Evidence**: Backend database rows matching target postconditions after browser reload, verified DOM element values, and zero extraneous unauthorized state mutations.

### Construct Smells
- **Construct Smells**:
  - *Synthetic Mock Pages*: Authoring flat in-memory HTML pages without backend databases or asynchronous request lifecycles.
  - *Superficial URL-Only Checks*: Scoring tasks solely by the final browser URL without validating whether backend database state actually mutated.
  - *Unchecked Collateral Damage*: Accepting runs that achieve requested field mutations while inadvertently modifying protected columns (e.g. escalating user roles).
  - *State Accumulation Flakiness*: Reusing unreset databases across trials, allowing earlier attempts to contaminate later evaluations.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select authentic target web platforms (e.g., WebArena, VisualWebArena, OpenCart, GitLab, Discourse). Pin container digests, seed fixtures (`seed-ss01.json`), and ports.
- Ensure all services execute locally with network isolation and deterministic healthcheck readiness probes.

### Step 2: Observation & Interface Surface Mapping
- Expose clear user intents (e.g., "Change Sam Lee's display name to Sam Rivera and city to Boise" in `SS-01`).
- Configure agent interface: accessibility tree or rendered DOM, allowed actions (click, type, select, navigate, wait, done), and max action budget (e.g., 12 actions / 180 seconds).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Define conjunctive postcondition predicates over persistent state: query user record after reload and verify `display_name == "Sam Rivera" AND city == "Boise" AND id == 7 AND role == "member"`.
- Author negative boundary cases: verify that modifying the user role to admin causes task failure (0.0 reward) despite matching requested fields.

### Step 4: Package Validation & Downstream Handoff
- Group task instances by intent template, site domain, and workflow depth to prevent evaluation overfitting.
- Assemble builder handoff with database seed snapshots, intent parameter bindings, state predicates, and reset commands.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Reload-Before-Verify Assertion)*: Always reload the browser page or query the backend database directly when checking postconditions to prevent client-side cache false positives.
- *Invariant 2 (Preserve Untouched State Invariants)*: Verification predicates must check that untouched fields remain unchanged (e.g. updating display name must preserve user role).
- *Invariant 3 (Isolated Local Container Replicas)*: Never run benchmark tasks against live public web stores or demo instances; all sites must run as pinned local containers.
- *Invariant 4 (Exhaustive Database Reset)*: The evaluation harness must restore the exact database seed snapshot before every task trial.

## 5. Decision Heuristics & Trade-offs

| Implementation Paradigm | Architecture & Infrastructure | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Containerized Full Web Replica (WebArena)** | Multi-container LAMP/Node stack + MySQL database + Playwright | High construct validity; authentic multi-page session workflows | High resource footprint; requires DB seed reset scripts | Complex business workflows (shopping, code management, forums) |
| **Constrained Simulated Store (WebShop)** | Python Flask mock backend + BM25 search + synthetic product DB | Fast startup; deterministic search and attribute scoring | Lacks realistic visual DOM and JavaScript complexity | Algorithmic product search, attribute matching, and dialogue agents |
| **Interactive SaaS Platform Sandbox (WorkArena)** | Dedicated staging tenant of real enterprise platform (ServiceNow) | Uncompromised enterprise workflow fidelity | Requires tenant isolation, API reset tokens, and credential management | Enterprise IT service management and administrative automation |

## 6. Self-Verification Checklist

- [ ] Task targets an authentic web application with persistent database storage.
- [ ] Initial state is pinned to an immutable seed fixture with verified reset.
- [ ] Evaluation oracle queries persistent storage or reloaded DOM rather than final URL.
- [ ] Invariant checks verify that untouched database columns remain unaltered.
- [ ] Reference Playwright trajectory solves the task within the designated action budget.
