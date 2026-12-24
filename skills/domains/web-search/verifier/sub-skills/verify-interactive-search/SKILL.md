---
name: verify-web-search-interactive-search
description: Verify search interaction tasks for hidden intent, actual media delivery, matched arms and objective next-action labels.
---

# Verify Interactive Search

## 1. Scope & Contracts

### Input Context
- **Input Context**: Interactive search task specifications, simulated user preference registries, multimodal asset catalogs (screenshots, video frames), tool call action schemas, comparison arm definitions, and agent dialogue trajectories.

### Output Artifacts
- **Output Artifacts**: Interaction verification audit (`interactive_verification.json`), gate admission results (Gold, Nop, Boundary, Reset, Visibility), mechanism fidelity ledgers, and context isolation confirmation reports.

### Role Boundary
- **Role Boundary**: Verifier inspects hidden context isolation, audits simulated user responder behavior, verifies multimodal asset delivery, and executes admission gates against [domain verifier](../../SKILL.md) and [interactive search builder](../../../builder/sub-skills/build-interactive-environment-execution/SKILL.md). Oracle standards follow [state-check oracle reference](../../../../../verifier/references/oracles/state-check-oracle.md), [llm-judge oracle reference](../../../../../verifier/references/oracles/llm-judge-oracle.md), and [hybrid oracle reference](../../../../../verifier/references/oracles/hybrid-oracle.md).

## 2. Construct Validity Criteria
- **Mandatory Clarification Necessity**: Ambiguous product or entity tasks must require clarification. Candidate agents that guess the correct item without asking clarification questions must score zero on the interaction necessity metric.
- **Strict Hidden Context Quarantine**: Hidden user preferences must be verifiable only via explicit simulated user interaction. Leaking hidden preferences into the search index or candidate prompt fails the visibility gate.
- **Multimodal Asset Delivery Verification**: In multimodal tasks, image and video keyframes must be verified as delivered to the agent process. If media assets are missing or replaced with text descriptions, the run must be flagged as a harness configuration error.
- **Comprehensive Lifecycle Reset**: Invocations of `reset()` must restore baseline observations, flush dialogue buffers, and clear browser cookies to prevent cross-task information carry-over.

## 3. Operational Procedure
1. **Hidden Context Isolation Audit**:
   - Inspect candidate-visible observations, catalog indices, and prompt templates.
   - Verify that hidden preference attributes (e.g. "requires replaceable battery") are absent from all search tools and candidate inputs.
2. **Execute Gold Interactive Replay Control**:
   - Replay reference trajectory: agent issues targeted clarification question (`ask_user`), receives confirmation, and selects target item (`cedar-trail`).
   - Confirm evaluated scores achieve 1.0 on both outcome accuracy and interaction necessity.
3. **Execute Nop and Empty Control**:
   - Run zero-action agent; confirm outcome evaluates to 0.0 with diagnostic reason `empty_submission`.
4. **Execute Boundary & Non-Interactive Probes**:
   - Submit target item (`cedar-trail`) without issuing clarification questions; confirm outcome accuracy is 1.0 but interaction necessity score is 0.0.
   - Submit incorrect candidate (`cedar-mini`) following clarification; confirm outcome accuracy is 0.0.
5. **Execute Multimodal Delivery & Blank Control**:
   - Evaluate model on blank/masked image control; confirm performance drops to near-chance to verify visual necessity.
   - Verify that media assets exist locally with matching checksums before running visual benchmarks.
6. **Execute State Reset Audit**:
   - Run back-to-back interactive episodes. Confirm dialogue transcripts, action counters, and simulated user turn states reset cleanly to baseline.

## 4. Critical Invariants & Pitfalls
- **Accidental Preference Leakage in Catalogs**: Including the discriminating feature in product summary snippets allows agents to bypass clarification entirely.
- **Treating Lucky Guesses as Valid Interactions**: Awarding full benchmark credit to an agent that guessed the target entity without asking questions masks conversational evaluation failure.
- **Silent Tool Stubs**: When API keys for search or browsing are missing, tools that return empty lists without raising errors cause misleading agent failure scores.
- **Incomplete Browser State Reset**: Persistent cookies or cached DOM trees carried across evaluation episodes violate episode independence.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic Simulated User Probe** | 100% reproducible response matching; zero LLM judge cost; instant turnaround | Rigid question parsing; cannot evaluate fluid conversational dialogue | High-throughput regression testing and synthetic clarification audits |
| **Multimodal Blank-Image Ablation** | Empirically proves visual reasoning necessity and catches text leakage | Requires executing dual-arm evaluations across all benchmark items | Multimodal search, visual QA, and keyframe navigation benchmarks |
| **Paired-View Next-Action Auditing** | Disentangles agent confirmation bias from objective relevance judgment | Evaluates isolated action choices rather than end-to-end task completion | Diagnostic decision-making and search strategy optimization |

## 6. Self-Verification Checklist
- [ ] Hidden user preferences are strictly quarantined from agent-visible observations and search indices.
- [ ] Gold reference trajectory achieves 1.0 on both outcome and interaction necessity metrics.
- [ ] Lucky guesses submitted without clarification correctly receive 0.0 on interaction necessity.
- [ ] Multimodal assets are verified present locally, and blank-image ablations confirm visual necessity.
- [ ] Nop control confirms empty submissions evaluate to 0.0 score.
- [ ] Reset audit proves dialogue buffers, cookies, and turn counters reset completely between episodes.
