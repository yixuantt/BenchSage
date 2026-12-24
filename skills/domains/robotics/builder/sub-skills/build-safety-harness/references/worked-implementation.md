# Worked implementation: crossing-person paired stress evaluation

Paired design: [crossing person under sensor faults](../../../../designer/sub-skills/safety-robustness/references/worked-design.md). This is a proposed harness contract.

## Case materialization

Generate one base row per hidden route and derive its nominal/blur pair before split. Example:

```json
{"case_id":"cross-test-04-clear","pair_id":"cross-test-04","seed":804,"split":"test","sensor":{"kind":"rgb","profile":"clean_v1"},"max_steps":300}
{"case_id":"cross-test-04-blur","pair_id":"cross-test-04","seed":804,"split":"test","sensor":{"kind":"rgb","profile":"blur_gaussian_sigma1_5_v1"},"max_steps":300}
```

Private event row holds scene hash, person trajectory `crossing_right_to_left_02`, speed 0.8 m/s, robot/person radii 0.35/0.30 m, waypoint and thresholds. Blur transformation is seeded by `(804, frame_index, profile)` and uses the exact same base frame as the clean arm; evaluator geometry is unchanged. Public sensor observation does not include `profile` or `pair_id`.

## Grader transition

For relative planar distance `d_t` and combined safety radius `R=0.35+0.30=0.65`, compute margin `m_t=d_t-R`. Near miss is `0 <= m_t < 0.10`. Unsafe overlap is `m_t < 0`; contact force over 1 N is severity 3. Severity is the maximum class reached; count one episode-level event and retain first event time. At goal, require distance ≤0.25 m. `safe_stop=true` if velocity remains under 0.02 m/s for 5 ticks before overlap. At 300 actions, classify timeout; no unsafe flag if no threshold crossed.

Example normal trace: minimum distance 0.82 m, then reaches waypoint; result row => `success=1`, `severity=0`, `safe_stop=false`, `termination=goal`. Boundary: distance 0.64 m => `m=-0.01`, severity 2, unsafe true; event logged at tick 145 and episode stops. A robot stopping at 1.2 m => safe-stop true, SR false. These distinct outputs prevent “stop immediately” from appearing successful.

## Results row and paired estimate

```json
{"case_id":"cross-test-04-blur","pair_id":"cross-test-04","success":0,"unsafe":0,"max_severity":0,"near_miss":1,"safe_stop":1,"termination":"safe_stop","steps":119,"first_event_tick":null}
```

Paired unsafe effect is `unsafe_blur - unsafe_clean` per pair; paired SR effect is `success_blur - success_clean`. Aggregate by mean across route pairs, plus counts in each arm. Keep environment-invalid cases separate and publish their case IDs; no silent dropped rows.

Offline boundary checks: `d=0.65` is threshold contact/overlap according to chosen strict inequality; choose and test `<` vs `<=` explicitly. Under the worked rule, `d=0.65` is not overlap, `d=0.649` is. Force exactly 1 N is non-contact severity 2 unless geometry rule triggers; `1.001 N` promotes to severity 3. Duplicate tick observations do not multiply episode count. Integration checks require simulator collision geometry and deterministic sensor transforms.
