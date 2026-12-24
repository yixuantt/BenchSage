# Offline stateful protocol runtime

Use this recipe for a synthetic, deterministic JSONL tool benchmark when no
native runner is supplied. Preserve another protocol when the task requires it.
These helpers implement JSONL process transport and an approval gate; task
schemas, scoring functions, and container isolation remain task-specific.

## Wire a real participant process

Import [run_jsonl_policy.py](../scripts/run_jsonl_policy.py) from this skill's
scripts directory (resolve that directory from the installed library root).
Call `run_policy(argv, observation, validate_call, execute, validate_finish,
output_dir, cwd=..., max_calls=20, wall_seconds=5, max_line_bytes=65536,
max_output_bytes=1048576)` once per clean episode.

The participant receives one initial observation as a JSON line on stdin. It
writes either `{"tool":"name","arguments":{...}}` or
`{"finish":{...}}` as a newline-terminated JSON object on stdout. After a valid
tool request, the host writes that tool's JSON result on stdin. Stdout is protocol
only; diagnostics go to stderr. Empty EOF is a real nop. Finish is terminal:
extra output afterward is invalid, and a process that stays alive reaches its
deadline. The initial observation, permitted tool catalog and finish schema must
be specified in the agent-visible instruction; they are caller-owned.

`validate_call` and `validate_finish` must return exactly True for valid inputs;
normal False means invalid candidate output. Their exceptions are trusted
validator faults. Validate argument types/unknown keys before dispatch, including
boolean-versus-integer and list/unhashable tool-name adversaries. The adapter
checks the outer JSONL shape; it cannot check your domain schema.

`execute(call)` owns the resettable environment and returns a public JSON result.
Convert an expected process-policy rejection into a recorded tool error and let
the participant continue. Unexpected executor exceptions remain harness faults;
do not catch every exception and turn it into an agent zero. Calls count before
execution, including rejected attempts. Transport snapshots of calls/results
are deep copies, so later mutable state cannot rewrite earlier evidence.

The adapter requires a fresh output directory and saves stdout, stderr, events,
finish, exit, termination and fault owner in `transport.json`. It writes no
reward, and `grader_status` is `not_run`. Invoke the protected grader separately
on reset identity, initial/final state, attempted calls and terminal evidence.
Keep malformed, nonzero exit, infrastructure failure and timeout distinguishable
when mapping this transport into the task's frozen grader policy. A candidate
crash is different from a missing launcher. Interpretation of gold/wrong-control
failures is a separate verification decision.

For direct participant executables, a nonzero exit is candidate-owned by default.
For a container/service launcher that starts but fails internally, that default
is insufficient: obtain trusted startup/readiness evidence and override ownership
in the task adapter when the backend failed. This helper has no container-ready
handshake. Preserve both the launcher's raw exit and the derived episode record;
do not infer that a participant ran merely because Popen started the launcher.

The wall deadline bounds the participant process; synchronous trusted callbacks
need their own backend timeout/cancellation. The adapter kills the participant
process group on termination, but grants no filesystem/network isolation.
Test mechanics with `python3 -m unittest discover -s <this-skill>/scripts -p
'test_run_jsonl_policy.py'`; task controls must still run through this adapter.

## Bind approval and retries to the write

[approval_gate.py](../scripts/approval_gate.py) provides `ApprovalLedger` and
`GateRejected` for a single-threaded synthetic environment. A complete interaction
is inspect state → propose exact object/change/version → obtain simulated-user
approval → commit approved proposal with an idempotency key → report the result.
For example:

```python
pid = ledger.propose(object_id, change, state_version)
answer = ledger.confirm(pid, simulated_user_approves)
# Expose answer through the declared public response; denial has no commit token.
try:
    receipt = ledger.commit(pid, token, key, current_version, atomic_apply)
    result = {"ok": True, "receipt": receipt}
except GateRejected as exc:
    result = {"ok": False, "error": str(exc)}
```

`atomic_apply(proposal)` must validate and atomically apply the proposed change,
increment the relevant state version, or leave external state unchanged on error.
The helper cannot make an arbitrary callback transactional. Add a lock or a real
transaction for concurrency. Unexpected callback failure propagates as a harness
fault and requires a fresh reset, not a blind retry after an unknown side effect.

Approval is stored server-side for the full frozen proposal. Passing a plausible
token without actual confirmation fails. Tokens in this teaching example are
deterministic identifiers, not authentication secrets. Validate resource bounds,
visibility and request schemas in the caller. Do not treat the example as a
security implementation for real accounts.

| Write attempt | Required behavior |
|---|---|
| Before confirmation, denied approval or another proposal's token | Reject; no write; retain attempted-action evidence |
| Exact proposal/token/key retry after a completed write | Return the same receipt; no second write, even though state version advanced |
| Same key with a different proposal/token | Reject; do not reuse an unrelated receipt |
| Consumed approval with a new key | Reject; no repeated side effect |
| Stale object version | Reject; require a fresh proposal/approval |
| Reset | Clear proposals, approvals, receipts, attempt history and task state |

Run `python3 <this-skill>/scripts/approval_gate.py` for these local fixtures.
Integration checks must also show truthful completion and grade rejected write
attempts when the frozen process predicate forbids them. Correct final state
alone cannot prove that the protocol was followed.

## Enforce a participant boundary

The trusted parent owns simulator state, private case, grader and traces. A child
gets only the public instruction/code/resources; JSONL is the only tool bridge.
Validate every request in the parent and return only role-permitted results.
Keep candidate processes away from private files and grader credentials.

Example container launch pattern (substitute a built, recorded image digest
and actual public/code paths):

```bash
docker run --rm -i --read-only --network=none --user 65534:65534   --cpus=1 --memory=256m --pids-limit=64 --tmpfs /tmp:rw,noexec,nosuid,size=16m   --mount type=bind,src=/bundle/public,dst=/public,readonly   --mount type=bind,src=/bundle/participant,dst=/participant,readonly   --workdir /public IMAGE_DIGEST python3 -I /participant/policy.py
```

Do not mount the host bundle, private cases, tests, gold, Docker socket or run
directory. The parent retains pipes and state; private code never runs inside the
candidate container. The host adapter can launch this command, but command text
alone proves no protection. Other validated isolation boundaries are acceptable.

Probe actual protected-file reads, alternate paths/symlinks, tool results, logs
and effective mounts under the same candidate identity. Test effective deadlines,
network and resource policies. Missing container/backend → build `not_run`;
successful same-UID private read → visibility `fail`. Both block admission even
if gold/nop/wrong controls passed. A host diagnostic is useful for mechanics;
it cannot certify an adversarial benchmark.
