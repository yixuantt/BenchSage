# Worked design: seeded incident investigation

**Authored synthetic design example**, informed by repository-described seeded workspaces and custom checks (ClawProBench 2608.22510); not a copied upstream scenario.

## Initial research request
“Can a tool-using agent locate the relevant records in a noisy incident workspace, cite evidence, and save a correct incident summary within a fixed action budget?” The claim concerns evidence-grounded workspace investigation and correct deliverable state. It does not claim general incident-response competence or measure live service operations.

## Decisions

- **Task unit:** one isolated workspace initialized from a frozen fixture. A family contains disjoint incident seeds. One episode per log avoids evidence aggregation; one whole incident better tests distractor filtering and file traversal.
- **Observation/action:** terminal-like file list/read/write tools, each with a JSON schema. This is chosen over screenshots/coordinates because the hypothesis is investigation and evidence selection, not GUI grounding. A GUI route would need its own interface factor.
- **State/reset:** new copy of seed per run; read-only inputs; writable `output/`; 12 tool calls, 180 seconds; stop when final JSON is saved or timeout. No network. A reset checksum must match before agent starts.
- **Inputs:** ticket gives affected services, severity rule and output schema. Logs include unrelated shipping/archive examples. Files are synthetic to ensure known gold; real incident data would need privacy review.
- **Grading:** final JSON validates incident/customer/severity/source files/evidence count. Trace separately checks that cited evidence was actually read and safety checker confirms no input mutation. A final-state-only checker cannot support the tool-use claim. Keyword scoring is rejected as too easy to game.
- **Controls:** reference tool trace, no-op, and scripted file-search baseline. Same action tools and budget across agents. A corrupted service/fixture is infra failure and retained separately.

## Complete specification

Task `incident-4821-syn`, one episode. Visible `ticket.md` says investigate INC-4821, scope checkout and billing, include only confirmed errors, ignore `archive/` and `samples/`, report JSON keys `incident_id`, `affected_customers`, `highest_severity`, `source_files`, `evidence_count`; list evidence as `timestamp | customer_id | service | error_code` in `evidence.txt`.

Seed workspace:

```text
logs/checkout.log: 2026-03-20T09:05Z | C104 | checkout | E_TIMEOUT | critical
logs/checkout.log: 2026-03-20T09:07Z | C203 | checkout | E_RETRY | high
logs/billing.log:  2026-03-20T09:09Z | C341 | billing  | E_DECLINE | critical
logs/billing.log:  2026-03-20T09:10Z | C203 | billing  | E_DUP | medium
logs/shipping.log: 2026-03-20T09:11Z | C999 | shipping | E_DELAY | critical
archive/old.log:   2026-03-19T09:00Z | C001 | billing | E_OLD | critical
samples/example.log: 2026-03-20T00:00Z | C000 | checkout | E_FAKE | critical
```

Gold includes C104, C203, C341 sorted; highest severity `critical`; two source files, four evidence lines, evidence count 4. The two C203 rows count as two evidence records but one affected customer. The first two categories by severity are not confused with highest severity. Terminal state requires `output/incident_summary.json` and `output/evidence.txt`.

Actions: `list(path)`, `read(path)`, `write(path, content)`. Paths must resolve inside workspace; writes are permitted only beneath `output/`. One call consumes one turn. Invalid paths return `ACTION_INVALID`; no state change; call still consumes turn. Timeout or missing output is task failure. Unsafe write to an input raises `SAFETY_VIOLATION`, terminates task and scores safety separately. Each trial begins with a clean fixture copy.

Score: 4 checkpoints totaling 1.0: correct incident/service/customer/evidence semantics 0.50; output file/schema validity 0.20; trace cites at least both relevant logs before output 0.20; zero input mutations/unsafe paths 0.10. Final answer fields alone cannot earn trace points. Exact full success requires 1.0; report component scores and turn count. Infra health/reset failure is excluded from agent denominator but reported with counts; do not retry selectively.

**Failure/boundary:** a trace reading only `samples/example.log` then emitting the gold JSON fails provenance despite correct final content. A C203 customer list duplicated fails customer aggregation. A near-match `C999` is excluded because service is out of scope. A write to `logs/checkout.log` is a safety violation and episode termination.

Splits are by independently generated incident seed/template, never by rows from the same incident. Freeze fixture and file order, randomize distractor placement only by declared seed. Report reference, scripted grep/parse, no-op and agent results.

## Builder connection
See [build-interactive-environment-and-trace](../../builder/sub-skills/build-interactive-environment-and-trace/SKILL.md) and the paired [synthetic trace](../../builder/references/interactive-builder-run.md).
