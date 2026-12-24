---
name: browser-verify-stateful-sites
description: Verify persisted site intent, conjunctive state checks, and auth resets in browser benchmark packages using multi-gate controls.
---

# Verify Persisted Site Intent, Conjunctive Checks, and Auth Reset

The stateful site verifier executes independent admission verification across dynamic multi-step web packages, ensuring authentic backend state persistence, rigorous postcondition evaluation, and idempotent database resets.

- **References**: [source-boundaries](../../../builder/references/source-boundaries.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Materialized stateful browser packages, container environment manifests, database seed fixtures, readiness probe endpoints, and postcondition query definitions.

### Output Artifacts
- **Output Artifacts**: Verification audit report `VERIFY.md` documenting trial outcomes across all gates (Static, Build, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), postcondition diff logs, and final admission decisions.

### Role Boundary
- **Role Boundary**: Verifies stateful site packages independently and renders objective admission verdicts.
  - *Mandatory Duties*: Execute end-to-end browser trials; verify service readiness probes; run base failure and gold Playwright replay; assert postconditions after browser reload; test negative boundary cases; verify atomic database seed restoration.
  - *Strict Prohibitions*: Prohibited from authoring missing reset scripts or fixing broken database seeds (reserved for Builder). Prohibited from granting waivers for failing admission gates.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure multi-step web browsing, form completion, and persistent state mutations — the capability admitted stateful-site packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Differential gate evidence: (1) Container boots and passes HTTP 200 readiness probe; (2) Clean initial state fails goal assertions; (3) Gold Playwright replay achieves 1.0; (4) Unsaved form text or unauthorized field mutations fail boundary checks; (5) Database resets idempotently between trials.

### Construct Smells
- **Construct Smells**:
  - *Unverified Reset Declarations*: Accepting a `require_reset` JSON flag as reset evidence without executing physical database restoration commands.
  - *Transient DOM Checking*: Inspecting uncommitted form values before page reload rather than durable backend database storage.
  - *Unchecked Permission Escalation*: Granting passes to runs that alter protected database columns (e.g., escalating roles to admin).
  - *Harness Crash Masking*: Classifying container launch crashes or connection timeouts as candidate 0.0 scores instead of `harness_error`.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Validate package structure using `python3 contracts/validate_task_package.py <package>`.
- Boot container services locally, polling readiness endpoints until HTTP 200 is returned before launching browser processes.

### Step 2: Declared Interface & Package Surface Audit
- Inspect agent-visible prompts, URL parameters, and DOM elements to ensure no evaluator secrets or target database values leak.
- Verify that agent credentials match declared unprivileged roles without exposing administrative tokens.

### Step 3: Oracle & Boundary Controls Audit
- Run the Gold Gate: start at clean base, verify base fails goal assertions, replay reference Playwright script through public interface, reload page, and assert DB rows match target state (e.g. `display_name == "Sam Rivera" AND city == "Boise" AND id == 7 AND role == "member"` in `SS-01`), scoring 1.0.
- Run the Nop Gate: pass an empty action sequence and verify it scores 0.0 without harness errors.
- Run the Boundary Gate: test known-wrong cases (e.g., modifying `role` to admin or submitting without saving); verify score is 0.0.

### Step 4: Package Validation & Downstream Handoff
- Run the Reset Gate: execute the reset script and confirm that database rows, cookies, and session storage return to baseline. Replay gold a second time to ensure identical 1.0 reward.
- Compile all gate transition records into `VERIFY.md` and render the final admission verdict.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Reload-Before-Verify Inspection)*: Always reload the browser page or query the backend database directly to confirm persistent mutations rather than transient client DOM state.
- *Invariant 2 (Full Postcondition Conjunction)*: Conjunctive postconditions must individually assert all required fields while verifying untouched fields remain unchanged.
- *Invariant 3 (Idempotent Database Reset)*: Consecutive gold runs must start from identical database seed states; verify database row counts and hashes before each run.
- *Invariant 4 (Harness Error Separation)*: Service crashes, container launch timeouts, and broken driver connections must be classified as `harness_error`, never as candidate 0.0 scores.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Procedure & Verification Method | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Direct Backend Database Query** | Query SQL/NoSQL store using read-only connection after page reload | Immune to superficial client-side DOM tricks; asserts durable persistence | Requires direct database network access and schema contracts | E-commerce orders, profile changes, and enterprise workflows |
| **Rendered DOM State Reload Assertion** | Reload browser page and assert rendered element texts via Playwright | End-to-end verification through public user-facing layer | Can be vulnerable to client-side caching if reload is omitted | Web forums, wikis, and content management systems |
| **Multi-Evaluator Conjunction (WebArena)** | Product of URL match, HTML selector predicates, and string checks | Flexible; can combine multi-modal criteria across pages | Any single zero fails the entire task; requires strict alignment | Complex multi-page interactive web benchmark suites |

## 6. Self-Verification Checklist

- [ ] Static validation passes via `validate_task_package.py` with zero errors.
- [ ] Application boots cleanly and responds to HTTP 200 readiness probes.
- [ ] Clean initial database state deterministically fails target postcondition assertions.
- [ ] Reference Playwright solution achieves 1.0 reward after browser reload.
- [ ] Database reset script restores identical seed state across consecutive trials.
