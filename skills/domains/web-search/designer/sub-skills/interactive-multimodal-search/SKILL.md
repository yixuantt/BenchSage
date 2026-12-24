---
name: interactive-multimodal-search
description: Design web-search tasks where success depends on clarification, visual/video evidence, action sequences, or controlled live/offline observations.
---

# Interactive and Multimodal Search

- **References**: [decision-patterns](../../references/decision-patterns.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Dynamic or interactive search environments, multimodal assets (webpage screenshots, images, video keyframes), ambiguous user information requests, simulated user preference profiles, and action-observation schemas.

### Output Artifacts
- **Output Artifacts**: Interactive task definitions (`task_spec.json`), paired comparison arm configurations (search-only, interact-only, joint search+interact, with-context ceiling), multimodal evidence bundles, hidden user intent registries, and behavioral observation protocols.

### Role Boundary
- **Role Boundary**: Designer defines the interactive dialogue protocol, ambiguity mechanics, multimodal grounding constraints, and paired observational views. Builder implements the stateful simulator, tool wrappers, and trace collectors; verifier audits gate criteria.

## 2. Construct Validity Criteria
- **Intentional Ambiguity & Clarification Necessity**: For interaction benchmarks, the initial query must be genuinely ambiguous across at least two viable candidates. Disambiguation must require interacting with the simulated user; search engine retrieval alone must not resolve the ambiguity.
- **Multimodal Evidence Indispensability**: For visual web search tasks, essential evidence must reside within visual or video keyframe elements. Tasks solvable purely via text parsing or HTML alt-text without visual reasoning fail construct validity.
- **Strict Separation of Hidden User State**: Hidden user intent, private preferences, and ground-truth target entities must remain strictly isolated from search indices and candidate-facing observation buffers.
- **Controlled Comparative Ablation Arms**: Evaluation must support controlled ablation arms differing by exactly one intervention (e.g. text-only vs multimodal, no-clarification vs interactive) to measure mechanism necessity.

## 3. Operational Procedure
1. **Define Environmental Protocol & Observation Space**:
   - Specify tool APIs (`web_search`, `visit_page`, `ask_user`, `inspect_image`).
   - Define exact schema for observation snapshots, image resolution, and action history representation.
2. **Construct Ambiguous Tasks and Hidden Context**:
   - Design queries with multiple plausible candidates sharing core features (e.g. two weather-sealed cameras).
   - Formulate hidden user preference profile (e.g. "requires replaceable battery") that uniquely identifies the target.
   - Restrict simulated user responses strictly to factual answers derived from the hidden profile.
3. **Curate Multimodal Evidence Bundles**:
   - Capture high-resolution webpage screenshots and video keyframes with verified timestamps.
   - Verify that image-derived facts cannot be scraped from raw DOM text or HTML metadata.
4. **Formulate Paired Observational Views**:
   - For next-action decision tasks (e.g. IBIS style), construct matched views:
     - *Agentic view*: Includes agent's self-generated prior search query and results.
     - *Observer view*: Presents identical results without self-initiation history.
     - *Direct view*: Question and search results only.
5. **Establish Multi-Dimensional Scoring Rules**:
   - Score terminal task success (target item selected or correct fact retrieved).
   - Score behavioral mechanism compliance: clarification necessity score (accuracy conditioned on asking a discriminating question) and visual grounding fidelity.

## 4. Critical Invariants & Pitfalls
- **Accidental Disambiguation Leakage**: Including the hidden preference attribute in the initial search catalog snippet allows agents to solve the task without ever asking the user.
- **Text-Sufficient Multimodal Tasks**: Multimodal web search tasks where images merely duplicate caption or alt-text degrade into basic text retrieval.
- **Over-Interaction Traps**: Failing to penalize extraneous or redundant clarification questions rewards agents that ask indiscriminate questions on straightforward queries.
- **Context Pollution Across Replays**: Interactive dialogue state and browsing session cookies persisting across evaluation episodes contaminate benchmark independence.

## 5. Decision Heuristics & Trade-offs

| Interactive Paradigm | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Simulated Clarification Dialogue** | Directly measures conversational active inquiry and disambiguation skill | Simulated user persona prompts may exhibit response drift | Customer service, shopping assistants, and enterprise search |
| **Multimodal DOM & Visual Browsing** | Tests authentic browser interaction, layout comprehension, and image evidence | High compute overhead; fragile web driver rendering dependencies | Complex webpage exploration and multimodal document extraction |
| **Matched View Next-Action Selection** | Rigorously decouples agent confirmation bias from objective relevance judgment | Confines evaluation to discrete action prediction rather than end-to-end task | Diagnostic decision-making and search strategy optimization |

## 6. Self-Verification Checklist
- [ ] Initial query is structurally ambiguous and requires simulated user interaction to resolve uniquely.
- [ ] Hidden user context is strictly quarantined from agent-facing observations and search catalog indices.
- [ ] Multimodal tasks require visual or video reasoning and cannot be solved via raw DOM alt-text alone.
- [ ] Evaluation specifies controlled ablation arms (with/without interaction, text/multimodal) sharing identical item IDs.
- [ ] Terminal scoring decouples final selection accuracy from intermediate interaction mechanism metrics.
- [ ] Follows reference designs in synthetic product ambiguity and paired next-action search fixtures.
