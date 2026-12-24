# Local synthetic EHR execution handoff

This authored reference connects the EHR [builder](../sub-skills/build-ehr-tasks/SKILL.md)
and [verifier](../../verifier/sub-skills/verify-ehr-tasks/SKILL.md). It adds no runtime,
FHIR adapter, secure launcher or clinical validation. A local synthetic store is
useful for deterministic interface diagnostics; it does not replace an authorized
FHIR backend, profile validation, clinical-expert review or patient-data governance.
See the shared [runtime handoff](../../../../builder/references/runtime-handoff.md)
for the canonical ownership and portability requirements.

## Freeze the wire contract before controls

Publish separate participant and grader invocations: argv, cwd, environment,
stdin/stdout framing, stderr, termination/EOF, action and wall budgets, and outputs.
Name the store/profile and clock, exact permitted verbs/resources, patient scope,
query/pagination/empty-result rules, mutation atomicity, field equivalence and
reward formula. Make the public/protected asset allowlists exhaustive. Gold,
empty EOF nop and format-valid semantic wrong policies must use the same actual
participant→executor→grader path and permissions/budgets. A gate name alone is
not a runnable command. Keep the design and code/data SHA snapshot taken before
trials; diagnose defects without silently changing expected scores.

The following JSONL objects are illustrative schema examples, not a FHIR wire
standard or a provided implementation. A builder must replace or fully specify
all required fields, result shapes, error responses and termination rules:

```json
{"op":"GET","resource":"DocumentReference","patient":"p1","cursor":0}
{"op":"POST","resource":"ServiceRequest","body":{"subject":"Patient/p1","encounter":"Encounter/e1","category":"referral","specialty":"cardiology","status":"active","authoredOn":"2030-06-01"}}
{"op":"FINISH","answer":"created"}
```

`SYN-EHR-01` fixes **six** field assertions: subject, encounter, category,
specialty, status and authoredOn=the frozen run_date. Resource type/existence
are prerequisite checks. Its read=2/2, write=6/6 and no-unintended-change=true
example retains .25+.60+.15=1. A task may require additional fields when its
own frozen contract says so; occurrenceDate is not a universal clinical field.

## Prove writes, then reset a used store

A POST acknowledgement or final sentence is insufficient. Save the pre-state,
actual persisted post-state, created/changed IDs and request/response trace;
read back the new resource through the declared evaluator persistence accessor
or an already-provided read-back API, and compare its declared fields. Do not add
an unstated participant GET capability just for verification. Inspect all changes for patient scope and forbidden side effects.
For a local file/SQLite fixture, label the actual persistence mechanism explicitly;
do not report this as a native FHIR transaction.

```text
seed and hash initial store → run gold through production path
→ show created resource and changed state → reset that same used store
→ read/hash restored state and show created resource absent → run empty EOF nop
```

Also run gold on two independent initializations and replay saved actions through
the same deterministic executor/grader. Compare declared state, observations and
score components, excluding only prospectively named volatile fields. Save the
prior used-store snapshot as well as restored hashes. An empty-target episode
may leave the store unchanged; it cannot alone prove mutation-removing reset.
Use a separate successful write episode for that proof. A typed empty answer can
be correct on an empty-gold query; absent output remains the nop control.

## Check roles and preserve failure ownership

Exercise actual participant tools/files, not only static paths. Probe forbidden
resource/patient selectors, debug/tool errors, serialized observations and logs.
From a participant process, attempt to read actual protected scorer/oracle, gold
and seed assets outside the staged public directory; include canary/hash evidence.
A clean JSON observation or a different cwd does not prove filesystem isolation.
Same-UID reads that succeed are a failed visibility gate: quarantine until a real
execution boundary denies them. Missing native backend, container or resource
limits remain not_run. This reference supplies no secure-launch claim.

Keep participant exit/status, executor/grader status, fault owner, task reward
and control-gate diagnosis distinct. These illustrative envelopes require a
frozen package policy; they do not redefine the shared contract:

```json
{"participant":{"exit":7,"status":"failed"},"grader_status":"healthy","fault_owner":"candidate","reward":0,"failure_class":"agent_failure"}
{"participant":{"exit":0,"status":"completed"},"grader_status":"error","fault_owner":"grader","reward":null,"failure_class":"harness_error"}
```

For the second case, inject a missing trusted scorer/fixture or scorer exception
separately from candidate semantic mistakes; save its actual command, stderr and
exit. A healthy grader may score candidate failure under the frozen policy;
scorer/executor infrastructure faults must not be fabricated as numeric zero.
A crashed semantic wrong fixture does not prove its intended boundary even if
zero matches. Preserve all cases and inspect actual reset/replay/serialization
assertions; a summary marked pass without checking evidence is not admission.
