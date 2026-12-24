# Worked design: agent authors a logistics audit benchmark task

**Authored synthetic example.** It measures task construction, not a solver's logistics score.

## Initial request
“Given one logistics reconciliation task and several sanitized attempts by a fixed target model, author exactly one new executable task package for the same task family that is novel, independently solvable, correctly graded, and calibrated to a prespecified difficulty band.”

## Decisions

- **One output task per episode:** easier to check exact package scope and cost. A ten-task batch would test throughput/diversity too and require a separate score.
- **Target family:** reconcile delivery exceptions against manifests and a policy. Use frozen synthetic records so gold values are independently recomputable; public real carrier records would add rights and temporal changes.
- **Inputs to author:** source task, schema, six target-model attempt summaries including failure/detour modes. The hidden reviewer keeps a rubric of 3 general modes (duplicate shipment, cutoff timezone, status precedence); author does not see it. This prevents directly copying the answer but means the judge requires validation.
- **Novelty:** the new task must include a meaningful change in work (different route, operation or constraint), not renamed IDs. Mechanical token/field diff flags candidates; independent reviewer resolves flagged cases.
- **Gates:** exactly one package; manifest/schema valid; reference solution passes; no-op fails; prompt/instructions contain no gold; no external model/API calls in verifier; hidden modes covered by later target-model attempts.
- **Difficulty:** target model runs K=4 in this teaching example; accept 1 or 2 passes (25–50%). K=4 is small for illustration and yields noisy rates; a real study should choose K via precision/cost analysis and keep held-out calibration tasks. This differs from AutoDataBench's K=6 and `[0.125,0.75]` band.

## Resulting task-author contract

Candidate package ID `logistics-new-001`, files: `task.json`, `inputs/shipments.csv`, `inputs/policy.json`, `gold/expected.json`, `verifier/grade.py`, `oracle/solve.py`, `manifest.json`. The author may deliver one of this structure. Its request asks for `output/exceptions.json` containing shipment ID, final status, normalized ETA (UTC ISO-8601), and reason code. Seed contains five rows including an event at 00:30Z before a route's 01:00Z cutoff, a duplicate shipment ID with later status, and an unknown status. Gold derives precedence `delivered > exception > in_transit`, latest event wins only within same shipment, duplicate shipment IDs are disambiguated by manifest order and flagged, unknown status becomes `review_required`. These exact rules are in visible `policy.json`, not hidden answer.

Task-author score is product of gates and quality: `validity_gate` (0/1) × `difficulty_gate` (0/1) × `coverage` (0–1). Validity passes only all package/oracle/no-op/leak/novelty checks. Difficulty passes if fixed target's 4-run pass rate lies 0.25–0.50. Coverage is fraction of three hidden failure modes elicited in target attempts, each binary with evidence. The mechanism formula makes an invalid task score zero regardless of cleverness. Report each term, unusable status and author time. A real evaluation would pre-register the gate set and coverage adjudication.

**Boundary case:** task compiles and oracle passes, but its verifier always returns 1; no-op gate catches it. Another submission replaces shipment names only; novelty gate rejects. If all four target attempts fail because environment dependencies are broken, classify infrastructure invalid rather than “hard.”

Splits are grouped by source task/family. Original attempts and hidden rubric never cross into scored solver test set. Keep a deterministic baseline author template and expert-authored task as comparisons. Preserve rejected candidates and gate reasons.

## Builder connection
See paired [family-builder-run](../../builder/references/family-builder-run.md). It carries exactly one seed, splits the two siblings, records gate outcomes, and labels all counts synthetic.
