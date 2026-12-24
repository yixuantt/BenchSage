---
name: browser-benchmark-designer
description: Design browser-agent benchmark tasks, defining interaction contracts, observation spaces, stateful environments, oracles, and builder handoffs.
---

# Design Browser Benchmarks

The browser benchmark designer translates capability research questions into rigorous, reproducible web task specifications. Ground all designs in authentic web complexity with dynamic DOM trees, asynchronous client-side rendering, multi-step navigation, and verified state persistence.

- **References**: [source-provenance](references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Capability claims, target web applications (e-commerce, CRM, code portals, content management systems), interaction constraints (headless/headed, network isolation), evaluation budgets (steps, time, tokens), and macro quotas from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Formal task specifications across sub-skills ([trace-grounding](sub-skills/trace-grounding/SKILL.md), [stateful-site-tasks](sub-skills/stateful-site-tasks/SKILL.md), [bounded-interactive-tasks](sub-skills/bounded-interactive-tasks/SKILL.md), [generated-artifacts](sub-skills/generated-artifacts/SKILL.md), [testing-robustness](sub-skills/testing-robustness/SKILL.md), [human-comparison](sub-skills/human-comparison/SKILL.md)), DOM observation schemas, action spaces, oracle formulas, reset policies, and builder handoffs.

### Role Boundary
- **Role Boundary**: Defines browser benchmark constructs, interaction protocols, and evaluation metrics.
  - *Mandatory Duties*: Ground tasks in authentic dynamic web applications; define deterministic episode start and stop rules; specify exact pre-action and post-action state verifiers; separate candidate observations from private oracle keys.
  - *Strict Prohibitions*: Prohibited from authoring container images or writing Playwright execution adapters (reserved for Builder). Prohibited from running verification admission gates or granting discretionary waivers (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous web agents across DOM tree parsing, multi-step goal decomposition, stateful form entry, cross-view navigation, and resilient recovery under dynamic client-side rendering.

### Observable Evidence
- **Observable Evidence**: Verified database state transitions after browser page reloads, deterministic element action execution records matching gold bounding selectors, captured network mutation payloads, and differential visual postconditions.

### Construct Smells
- **Construct Smells**:
  - *Synthetic Mock Pages*: Authoring flat single-page HTML files lacking client-side JavaScript, responsive styling, or realistic DOM hierarchy.
  - *Raw Substring Matching*: Grading task completion by searching for raw substrings in unrendered HTML source rather than evaluating rendered DOM states or database mutations.
  - *Trivial Single-Step Shortcuts*: Designing tasks answerable via a single click on an isolated mock button without navigating multi-page workflows.
  - *Unpinned Live Web Drift*: Pointing evaluation runs at mutable public web services subject to layout updates, rate limits, or network failures.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select authentic target web platforms exhibiting realistic architectural complexity (e.g., OpenCart, GitLab, Discourse, WordPress, or specialized interactive web apps). Pin container image digests, database schemas, and initial seed state.
- Enforce network boundary conditions: all target sites must run locally within container networks with zero external internet dependencies.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero observations (initial URL, sanitized DOM tree, accessibility tree snapshot, or viewport screenshot) and action schemas (click, fill, select, navigate, press_key, scroll, wait, stop).
- Enforce strict visibility boundaries: strip evaluator canary strings, target element IDs, and hidden test fixtures from agent-visible DOM nodes.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Author state-check and trace oracles: require post-interaction browser reload followed by backend database query or rendered DOM assertion.
- Design negative and boundary controls: empty/no-op action sequences must score 0.0 reward; out-of-order form submissions or clicking distractor controls must fail admission checks.

### Step 4: Package Validation & Downstream Handoff
- Partition evaluation splits by website domain, intent template, and workflow archetype to prevent overfitting to specific site layouts.
- Compile builder handoff package with target configurations, seed databases, action schemas, and reference trajectories.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Dynamic DOM Rendering)*: Target web environments must instantiate authentic dynamic DOMs with client-side JavaScript execution; static unrendered strings cannot measure interaction capabilities.
- *Invariant 2 (Stateful Reload Verification)*: Verifying state mutations must reload the browser view or query backend data stores directly, ensuring mutations persisted beyond temporary client memory.
- *Invariant 3 (Offline Determinism & Zero Network Drift)*: Web applications must run as local containerized replicas or frozen offline WARC snapshots; never rely on external public websites for benchmark grading.
- *Invariant 4 (Strict Visibility Isolation)*: Answer masks, hidden locator IDs, and gold action sequences must never leak into the model-visible DOM tree or accessibility snapshot.

## 5. Decision Heuristics & Trade-offs

| Web Benchmark Paradigm | Architecture & Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Locally Hosted Web Application** | Containerized web stack (e.g. Node/Django/PHP + MySQL) with Playwright harness | High realism; authentic state mutations, dynamic AJAX, full session lifecycle | Higher resource footprint; requires deterministic DB seed reset per episode | End-to-end task completion (e-commerce, CMS, CRM workflows) |
| **WARC Web Archive Replay** | Deterministic local HTTP replay of frozen multi-page web crawl | Lightweight; identical network responses; zero external drift | Limited interactive mutations; cannot easily simulate complex backend writes | Information retrieval, web navigation, multi-hop fact finding |
| **Synthetic Responsive Multi-Page Portal** | Procedurally generated web application with deterministic REST/DOM state | Precise control over state graph, distractors, and difficulty levels | May exhibit synthetic layout patterns if not carefully designed | Diagnostic evaluations of specific agent grounding and recovery behaviors |

## 6. Self-Verification Checklist

- [ ] Target web app boots cleanly locally with zero external network dependencies.
- [ ] Task requires multi-step navigation or state mutation rather than single-click trivialities.
- [ ] Evaluation oracle verifies persisted backend state or post-reload rendered DOM.
- [ ] Gold action sequences and evaluator secrets are strictly hidden from agent observations.
- [ ] Empty or no-op action sequences deterministically score 0.0 reward.
