---
name: build-interactive-environment-execution
description: Implement task-specific reset/step adapters and trace capture for clarification, live/cached browsing, image or video search, preserving hidden context and controlled comparison arms.
---

# Interactive Environment Execution

- **References**: [implementation-patterns](../../references/implementation-patterns.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer specifications for interactive environments, dialogue protocols, simulated user preference registries, multimodal asset manifests (screenshots, video keyframes), action quotas, and comparison arm configurations.

### Output Artifacts
- **Output Artifacts**: Stateful execution harness (`harness.py`), `reset()` and `step()` lifecycle adapters, action trace loggers (`traces.jsonl`), hidden context isolation wrappers, and multi-arm evaluation scorecards.

### Role Boundary
- **Role Boundary**: Builder constructs environment state machines, simulated user responders, tool wrappers, and trace recording infrastructure. Designer provides conversational and multimodal schemas; verifier validates isolation and reset gates.

## 2. Construct Validity Criteria
- **Strict Hidden Context Isolation**: Simulated user preference profiles and hidden disambiguation criteria must be accessible only to the responder component and strictly quarantined from agent-visible observations and catalog search indices.
- **Idempotent Episode Reset**: Invocations of `reset(task_id)` must restore identical pristine state: clearing dialogue history, reset turn counters, and restoring initial deterministic observations without carrying over cookies or caches.
- **Matched Experimental Arms**: Comparative arms (e.g. search-only, interact-only, joint search+interact, with-context ceiling) must execute against identical task IDs, model parameters, and budget quotas to ensure rigorous causal attribution.
- **Comprehensive Trace Observability**: Execution harnesses must log full agent action sequences, tool inputs, raw observation outputs, latency, and error types atomically to disk.

## 3. Operational Procedure
1. **Quarantine Scorer and Hidden Data**:
   - Store public task definitions separately from hidden context and gold answer keys.
   - For interactive clarification tasks, bind hidden preferences directly into the simulated user responder function without exposing them to search tool databases.
2. **Implement Lifecycle Adapter Endpoints**:
   - Expose explicit lifecycle methods: `reset(task_id) -> observation` and `step(action) -> {observation, done, error}`.
   - Enforce action type schemas, per-round timeouts, and maximum action budgets.
3. **Assemble Simulated User Responder**:
   - Implement deterministic or rule-based responder that answers clarification questions using only the hidden preference profile (e.g. answering `yes`/`no`/`unknown`).
   - Prevent responder from volunteering unrequested hints or revealing candidate identifiers prematurely.
4. **Deploy Multimodal Asset Manifest Resolvers**:
   - For visual/video search tasks, resolve image and keyframe assets from verified local manifests.
   - Validate asset checksums; record missing media as infrastructure setup errors rather than agent answer failures.
5. **Implement Multi-Arm Evaluation**:
   - Execute benchmark across controlled condition arms (e.g., `search_only`, `ask_only`, `full_with_context`).
   - Compute final task outcome accuracy alongside mechanism fidelity metrics (e.g. clarification necessity score, action prediction accuracy in IBIS-style views).
6. **Boundary Fixture Testing**:
   - Validate synthetic shopping ambiguity fixture: confirm agent choosing correct product without asking scores 0 on interaction necessity; confirm `ask_user` retrieves required attribute.

## 4. Critical Invariants & Pitfalls
- **Accidental Information Bleed via Tool Traces**: Printing hidden user context or private answers in debug logs or error traces that become visible to agent context windows destroys evaluation validity.
- **State Leakage Across Consecutive Episodes**: Retaining browser cookies, DOM caches, or previous chat turns across episode boundaries leads to cross-test contamination.
- **Selective Infrastructure Retries**: Retrying tasks that failed due to wrong agent answers while failing to retry tasks with backend API timeout drops produces invalidly skewed scores.
- **Uncontrolled Action Space Variations**: Comparing agent performance across arms with differing tool availability without normalizing action count budgets invalidates efficiency comparisons.

## 5. Decision Heuristics & Trade-offs

| Interactive Execution Backend | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Rule-Based Simulated Responder** | 100% deterministic, zero LLM API cost, instant response latency | Restricted to pre-scripted attribute queries and rigid syntax | High-throughput unit testing and synthetic clarification benchmarks |
| **LLM-Powered Persona Responder** | Handles diverse, natural language clarification queries and nuances | Potential prompt drift, non-deterministic responses, higher API cost | Complex conversational discovery and open-ended user simulation |
| **Headless Browser Sandbox (Playwright)** | Full fidelity web DOM rendering, JavaScript execution, and screenshot capture | Heavy CPU/memory consumption; potential driver crashes and timeouts | Realistic end-to-end web navigation and multimodal browsing benchmarks |

## 6. Self-Verification Checklist
- [ ] Hidden user context is strictly quarantined and inaccessible to catalog search tools or agent observations.
- [ ] `reset(task_id)` restores identical initial observations and resets all episode state counters.
- [ ] Multi-arm evaluation executes across identical task IDs with matching model decoding settings.
- [ ] Execution logger captures complete action sequences, tool inputs, observation payloads, and errors.
- [ ] Evaluator decouples terminal selection accuracy from behavioral mechanism metrics (e.g. clarification rate).
- [ ] Shipped synthetic clarification and next-action fixture tests pass deterministically.
