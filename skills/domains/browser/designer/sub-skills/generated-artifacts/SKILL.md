---
name: design-generated-web-artifact-benchmark
description: Design benchmarks where agents generate websites or apps and artifacts are evaluated on build, function, and visual quality.
---

# Design Generated Web Artifact Benchmarks

The generated web artifact designer specifies benchmarks where autonomous agents generate complete websites, web applications, or interactive UI components evaluated on buildability, functional correctness, and visual appearance.

- **References**: [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Natural language application briefs, wireframes, functional requirement checklists, asset directories, and execution budgets.

### Output Artifacts
- **Output Artifacts**: Application generation task specifications (`GA-01`), submission directory contracts (`start.sh`, `index.html`), functional assertion scripts, visual appearance rubrics, and builder handoffs ([build-generated-artifacts](../../../builder/sub-skills/build-generated-artifacts/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines generation requirements, build contracts, and multi-tier evaluation rubrics.
  - *Mandatory Duties*: Specify exact submission directory structure; separate build readiness from interactive functional assertions and visual layout scoring; enforce offline dependency restrictions; define negative controls.
  - *Strict Prohibitions*: Prohibited from writing deployment scripts or packaging runtime servers (reserved for Builder). Prohibited from running verification trials or certifying builds (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate agent full-stack web development abilities: translating natural language requirements into working HTML/CSS/JavaScript artifacts, ensuring responsive layout, and implementing functional interactive behaviors.

### Observable Evidence
- **Observable Evidence**: Successful application boot responding on local HTTP port, passing automated Playwright interaction assertions, and high rubric scores on layout hierarchy and aesthetic coherence.

### Construct Smells
- **Construct Smells**:
  - *Static AST-Only Scoring*: Evaluating generated code solely through static string matching or AST checks without executing the application in a live browser.
  - *External CDN Dependencies*: Allowing web applications to pull external scripts, fonts, or stylesheets during offline grading.
  - *Confounded Failure Attribution*: Collapsing build crashes and partial functional defects into an undifferentiated 0.0 score without reporting separate build rates.
  - *Uncalibrated LLM Judges*: Employing open-ended LLM judges to rate web quality without rubric anchors, blinded comparisons, or inter-rater agreement checks.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Author balanced application briefs spanning productivity tools, e-commerce storefronts, dashboard portals, and games (e.g., WebGen-Bench, WebDevJudge, IWR-Bench).
- Provide local asset bundles (icons, fonts, images) and define the submission directory structure (`src/`, `index.html`, `start.sh`).

### Step 2: Observation & Interface Surface Mapping
- Expose clear functional requirements: describe required inputs, controls, expected state transitions, and responsive viewport requirements (e.g., Chromium 1280x800).
- Prohibit network access during generation and execution: all dependencies must be pre-bundled or self-contained.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual-path evaluation oracles: (1) automated Playwright functional test suite validating core interactions (e.g. adding and removing list items in `GA-01`); (2) visual appearance rubric scoring visual hierarchy, alignment, contrast, and spacing on a 1–5 scale.
- Author negative controls: specify outcomes for inert controls (e.g. Add button does not append row, yielding functional score 2/5 and build pass 1/1).

### Step 4: Package Validation & Downstream Handoff
- Group tasks across application domains and complexity tiers to evaluate generalization across UI patterns.
- Assemble builder handoff with prompt briefs, submission schema specifications, headless browser test sequences, and rubric anchor sets.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Offline Dependency Containment)*: Generated applications must run entirely offline using local assets; external CDN links or unbundled dependencies violate test reproducibility.
- *Invariant 2 (Strict Multi-Tier Metric Separation)*: Buildability, functional correctness, and visual aesthetics must be measured as separate orthogonal metrics with distinct denominators.
- *Invariant 3 (Deterministic Startup Timeout)*: Enforce a strict build and startup timeout (e.g., 60 seconds); services failing to respond within budget are marked build-failed.
- *Invariant 4 (Blinded Aesthetic Evaluation)*: Appearance judges must evaluate rendered screenshots blindly against reference anchors, with model identities and metadata stripped.

## 5. Decision Heuristics & Trade-offs

| Evaluation Paradigm | Focus & Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Automated Functional E2E Suite** | Headless Playwright script executing user workflows and asserting DOM state | Objective, binary pass/fail; deterministic and fast | Does not measure aesthetic appeal or visual design quality | Core interaction logic, form submission, and stateful widgets |
| **Anchored Visual Rubric Grader** | Multi-criteria rubric (1–5) evaluated against paired visual anchor screenshots | Measures design aesthetics, spacing, typography, and layout balance | Adds evaluator variance; requires calibration against human ratings | Frontend UI design and visual styling benchmarks |
| **Hybrid Interaction & Visual Score (IWR)** | Weighted combination of functional assertion score (IFS) and visual similarity (VFS) | Comprehensive; balances operational correctness with visual fidelity | Weights require empirical justification per target domain | Complex web application and landing page reconstruction |

## 6. Self-Verification Checklist

- [ ] Submission interface specifies exact directory structure and offline execution constraints.
- [ ] Build readiness and functional interaction assertions are tracked as separate metrics.
- [ ] Functional test sequences exercise all required user interactions in a live browser.
- [ ] Visual evaluation specifies concrete rubric anchors and blinding protocols.
- [ ] Negative control cases confirm that inert controls are correctly penalized by functional assertions.
