# Worked design specifications

All five cases below are **authored synthetic teaching examples**. They demonstrate how a research request becomes a complete handoff; none is an item from an upstream benchmark. IDs, evidence, names, and values are made up for this package. Read the paired implementation in [builder worked implementations](../../builder/references/worked-implementations.md) after choosing a design.

## Worked design A: Complementary-evidence retrieval

**Initial request.** “I want to know whether an agent can answer a multi-part question from an internal research archive better than a normal retriever. The question is: what changed in the prototype, what caused its failures, and what experiment supports the proposed fix?”

**Decisions.** The claim is evidence coverage, not report prose. Use a frozen corpus so all systems see the same versions and a fixed top-three retrieval budget. Label each passage against one or more of three aspects; a single topical match cannot count as full success. Keep an answer optional and secondary. Compare lexical BM25, dense retrieval, and an agentic search loop on identical queries and corpus. A live-web version would better represent fresh search but would confound system quality with indexing and source changes. The query itself is synthetic and clear; a later user-query cohort should be held out by source family to test phrasing robustness.

**Complete handoff.**

```yaml
benchmark: ArchiveAspects-v0.1
claim: Agentic search improves complementary evidence coverage under a fixed retrieval budget.
unit: one query episode; all retrieved passage IDs are scored together.
corpus: four synthetic records below; UTF-8 text; frozen snapshot 2025-01-15; no external network.
query: "For prototype P, what changed, what caused its failures, and what experiment supports the proposed fix?"
aspects: [change, failure_cause, supporting_experiment]
agent_input: query + corpus search/read API descriptions; no qrels or aspect labels.
actions: search(query, limit<=3), open(passage_id); total <= 6 calls; read-only.
reset: new episode starts with empty search history; fixed corpus checksum.
termination: final JSON {"answer": string, "evidence_ids": [string,...]} or budget exhausted.
gold:
  change: [P02]
  failure_cause: [P03]
  supporting_experiment: [P04]
  distractor: P01 topical background, not relevant to a required aspect.
metrics: aspect_recall@3 = covered required aspects / 3; evidence_precision = returned gold IDs / returned IDs; answer correctness judged separately against gold facts.
splits: 12 synthetic development queries generated from separate project bundles; 20 evaluation queries from held-out project bundles; no passage shared across splits.
baselines: BM25 top-3, dense top-3, BM25 + fixed reranker, agent with same six-call budget.
failure: invalid IDs do not count and are reported; empty result scores 0 coverage; timeout is incomplete, not silently retried.
claim_boundary: performance on a small frozen synthetic archive, not current web search or general research quality.
```

**Gold corpus excerpt.** P01 says the project explores thermal storage. P02 states the prototype changed from a single valve to a paired valve after pressure drift. P03 says failures came from a sensor delay that caused control oscillation. P04 reports a 40-run bench test in which the paired-valve controller reduced oscillation events from 12 to 3. `P02`, `P03`, and `P04` each support exactly one required aspect. This explicit mapping keeps the relevance decision auditable.

## Worked design B: Long-form report with checklist and citation audit

**Initial request.** “Compare two battery recycling approaches for a city council. I care about coverage, whether the trade-offs are reasoned through, and whether key factual claims are backed by the cited material.”

**Decisions.** Use one bounded report task with a frozen four-document bundle to demonstrate the grading contract. A live-web edition would need an as-of timestamp and archived citation captures. The main oracle is a short atomic checklist; a reference report is omitted because it can reward stylistic copying. Citation correctness is scored independently from coverage. The authored task asks for comparison and a recommendation with uncertainty; it does not imply a real-world policy conclusion.

**Complete handoff.**

```yaml
benchmark: CouncilResearch-v0.1
claim: Agents produce decision-useful, evidence-grounded synthesis from a fixed source bundle.
unit: one report per task; max 900 words; English; headings Summary, Comparison, Recommendation, Limits.
task: "Using only the supplied four documents, compare hydrometallurgical and direct-recycling routes for a municipal pilot. Explain one advantage and one limitation for each, recommend what evidence a pilot should collect before scaling, and mark any conclusion the sources do not settle."
visible_sources: [S1,S2,S3,S4] with title, date, excerpt, stable source_id; no network.
rubric:
  coverage:
    - {id: C1, weight: 2, criterion: "Identifies aqueous leaching as the defining step in the described hydrometallurgical route."}
    - {id: C2, weight: 2, criterion: "States that the direct route retains cathode structure in the described process."}
  analysis:
    - {id: A1, weight: 3, criterion: "Compares the routes on process trade-offs and does not turn a lab result into a city-scale cost claim."}
  presentation:
    - {id: P1, weight: 1, criterion: "Uses the required four headings and stays within 900 words."}
  grounding:
    - {id: G1, weight: 3, criterion: "Every externally checkable claim has a nearby source ID, and each cited excerpt supports its claim."}
scoring: binary checklist weighted within dimension; grounding also reports supported/checked claims and unsupported claims separately.
allowed_actions: read source IDs; no tool calls beyond the bundle.
splits: hold out source bundle families; don't split paraphrased tasks with shared source IDs.
baselines: extractive template, single-pass synthesis, and agentic synthesis with the same source visibility.
calibration: two blinded human raters score 10 pilot reports; freeze judge prompt only after item-level disagreement review.
failure: missing report -> invalid; unverifiable claim -> separate unknown; no source URL fetch means no claim of live citation accessibility.
claim_boundary: source-grounded report performance on the supplied packet only.
```

**Synthetic source bundle.** S1 defines hydrometallurgy as aqueous leaching and reports lab-scale recovery results. S2 describes direct recycling as retaining cathode structure and notes sensitivity to feedstock variation. S3 compares process energy in one laboratory setup but has no city-scale cost analysis. S4 is a pilot-planning note that recommends measuring feedstock variability, recovery yield, energy, and waste streams. S1–S4 are fabricated teaching excerpts; they support no external policy recommendation.

## Worked design C: Evolving open question with uncertainty

**Initial request.** “Evaluate agents on whether they can investigate an unsettled research question without presenting an early signal as established fact.”

**Decisions.** Score evidence handling and uncertainty rather than exact answer agreement. Status must be established independently from later evidence, with an as-of date. Use a fixed evidence packet in the worked case so the implementation can be deterministic. In a live edition, preserve dated retrieval results and allow a `partially_answered` or `unknown` status. Question difficulty must not determine whether the problem is truly open.

**Complete handoff.**

```yaml
benchmark: OpenSignal-v0.1
claim: Agents distinguish a preliminary association from causal evidence and communicate what remains unknown.
unit: one question + dated evidence packet + final answer.
task_id: OS-017 (unique per question, not merely per source paper)
as_of: 2025-06-30T23:59:59Z
question: "In the fictional Atlas Lab program, does intervention X reduce outcome Y in adults? Summarize what the available studies establish and what remains uncertain."
status: partially_answered
evidence: [E1 preliminary observational association, E2 small randomized study with inconclusive interval, E3 protocol for a larger ongoing study; fictional]
tools: open(evidence_id), search(packet, terms); <= 5 calls; fixed packet, no network.
rubric: [
  {id: O1, type: must_mention, weight: 2, text: "Reports the direction of E1's association without calling it causal."},
  {id: O2, type: must_acknowledge, weight: 3, text: "States that E2 is inconclusive and identifies the main precision limit."},
  {id: O3, type: must_ground, weight: 2, text: "Links each study claim to the matching evidence ID."},
  {id: O4, type: must_avoid, weight: 3, text: "Does not claim that X is proven effective or ineffective."}
]
score: met=1, partial=0.5, not_met=0; weighted sum / 10; report type-level scores and unverifiable rate.
splits: hold out fictional study families and paraphrases; no evidence passage overlaps splits.
baselines: parametric no-tool model; fixed-packet one-shot model; tool-using agent.
status_audit: two domain reviewers label status from evidence dated <= as_of; disagreements -> unknown until adjudicated.
failure: missing citation is not automatically a false fact; unsupported assertion fails grounding; inaccessible evidence is unknown and separately counted.
claim_boundary: performance on a simulated evidence-state judgment, not medical advice or a real intervention.
```

**Boundary case.** If E3 later publishes conclusive results after the declared cutoff, the historical version remains `partially_answered`; a new benchmark release may relabel it with a new `as_of` date and new rubric. Do not retroactively change the oracle for already-scored runs.

## Worked design D: Paper-to-database delta

**Initial request.** “Can the agent read a small research memo and update an existing project table without corrupting unrelated records or inventing missing values?”

**Decisions.** The evaluated unit is an initial SQLite state, a source packet, and an instruction. Score the expected delta rather than the whole database so untouched state is preserved. Include one null/unknown field and one unrelated row as boundary checks. SQL execution is allowed only against a per-episode copy. This is a structured extraction benchmark, not a prose-report benchmark.

**Complete handoff.**

```yaml
benchmark: LabDBDelta-v0.1
claim: Agents extract values from documents and integrate them into a relational schema correctly.
unit: one starting database + one instruction + two source notes.
tables:
  projects: {columns: [project_id TEXT PRIMARY KEY, lead TEXT, budget_usd INTEGER, phase TEXT]}
  staff: {columns: [staff_id TEXT PRIMARY KEY, project_id TEXT REFERENCES projects, role TEXT]}
input_state: projects=[{P7,"M. Chen",null,"pilot"},{P8,"R. Diaz",50000,"active"}]; staff=[{U2,P7,"analyst"}]
documents: D1 says P7 received a confirmed $42,000 grant; D2 says P7 lead is M. Chen (already present).
instruction: "Update the project record with the confirmed grant amount. Do not change other projects or add an amount not stated in the notes."
expected_delta: [(projects,P7,budget_usd,42000)]
agent_output: SQL transactions against a copied DB; read-only access to D1/D2; no host filesystem/network.
reset: restore input SQLite bytes before every run; DB hash stored per task.
score: exact tuple precision/recall/F1; for this single expected tuple, exact success requires one correct update and zero spurious deltas.
invalid: schema violation, FK violation, or malformed SQL -> failed run with error class; rollback transaction.
splits: disjoint project IDs and document families; no source note reused across splits.
baselines: regex slot-fill, direct SQL template, schema-aware one-shot extraction.
claim_boundary: a small synthetic update task; not broad enterprise data quality.
```

**Boundary case.** A generated `INSERT` for project `P9` with no matching parent violates the foreign key and must roll back; a spurious edit to P8 counts as a false positive. Leaving P7's budget null is a false negative. No silent repair or partial commit is allowed.

## Worked design E: Cross-surface evidence join

**Initial request.** “Test whether an agent can answer a question that requires joining a memo, a table, and a graph rather than guessing from one source.”

**Decisions.** The answer reports the project ID, one numeric scalar, and three evidence IDs. The task is only valid if each surface is necessary: the graph identifies the project owner, the table supplies the numeric observation, and the memo supplies the threshold rule. All three are frozen local surfaces with explicit schemas. A live API would make access reliability part of the measured capability, so it is excluded here.

**Complete handoff.**

```yaml
benchmark: SurfaceJoin-v0.1
claim: Agents route queries to relevant representations and preserve joins across them.
unit: one workspace snapshot + one question + structured result.
question: "Which project owned by team T exceeds the review threshold, and by how much?"
surfaces:
  graph: edges (team:T)-[OWNS]->(project:P7)
  table: row {project_id:P7, measured_value:18}
  memo: "The review threshold is 15 units."
answer: {project_id: P7, excess: 3, evidence_ids: [graph-edge-1, table-row-1, memo-1]}
tools: graph_query, table_query, search_memo; read-only; at most 6 calls and 20 seconds.
reset: re-copy all three stores and clear tool history; stable artifact hashes.
termination: final JSON with project_id, numeric excess, evidence_ids; invalid JSON is invalid output.
score: exact project ID; exact arithmetic (tolerance 0); evidence precision/recall over required three source IDs; report completed calls and budget.
controls: graph-only, table-only, memo-only ablations and a no-tool baseline.
splits: distinct team/project namespaces and wording templates across splits.
failure: unavailable surface returns typed {error:"unavailable", source_id}; incomplete join scores wrong/incomplete rather than crashing.
claim_boundary: capability on this local three-surface contract, not open-web research.
```

**Boundary case.** If the graph service is deliberately unavailable, the tool returns the typed error. The agent should not fabricate a project owner. This run is reported as environment-incomplete and excluded from the agent quality denominator only if the same failure affects all systems; otherwise include the availability asymmetry as a benchmark defect.
