# Worked implementation: payload-robust controller artifact

Paired with [mobile-base controller design](../../../../designer/sub-skills/artifact-engineering/references/worked-design.md). The names and schema below are an authored implementation contract, not RLE-Bench task files.

## Agent image and artifact

Agent workspace contains `/workspace/instruction.md`, `/workspace/scene.xml`, nominal payload spec, public API docs and `/workspace/controller.py` starter. It excludes `grader/`, hidden seeds, gold controller and evaluator thresholds. Artifact exports `make_controller()`. Verifier imports the copied artifact and calls `reset(context, seed)` then `act(observation)` every 0.05 s. Return must be two finite floats `(v,w)` within `[-0.5,0.5] m/s` and `[-1.5,1.5] rad/s`.

Local development permits 1200 s, 2 CPUs, 4096 MiB and 200 step calls. Hidden verifier permits 300 s for 12 episodes (4 seeds × 3 payloads) in a separate image, each ≤300 simulator seconds, with no network. Store exact image digest, simulator version and artifact SHA-256. Raw simulator records never enter the agent container.

## Grading sequence and output

1. Import module; timeout/import exception => `invalid_artifact`.
2. Check file bytes ≤1 MiB and required call signatures.
3. For each hidden episode, call reset, run 20 Hz controller until waypoint within 0.15 m for 2 s, fall, invalid action or 300 s.
4. At each state, evaluator computes tilt and waypoint distance. Per-episode pass requires waypoint completion and tilt <20° for full run. Fall/NaN/timeout fails that episode.
5. Score task = arithmetic mean of 12 binary passes; retain per-load conditions, max tilt, time, and terminal status.

Example candidate gets 11/12 pass: nominal 4/4, 0.5 kg 4/4, 1.0 kg 3/4 (one rollout reached target but tilt peaked at 22°). Reward is `11/12=0.916666...`, not 1 because reaching target alone is insufficient. Result:

```json
{"task_id":"controller-payload-generalization-01","artifact_sha256":"...","n_episodes":12,"n_pass":11,"score":0.9166666667,"by_payload_kg":{"0.0":{"pass":4,"n":4},"0.5":{"pass":4,"n":4},"1.0":{"pass":3,"n":4}},"invalid_artifact":false,"timeouts":0,"verifier_version":"controller-v1"}
```

Boundary: controller returns `[NaN,0]`; action validator terminates that rollout as `invalid_action`, one fail. Controller loops forever in `make_controller()`; process supervisor stops at 300 s and records `agent_timeout`, not a missing score. A 1.01 MiB file fails size limit before simulator startup.

## Checks and limits

Offline: valid/invalid signature fixture, size boundary (exactly 1 MiB accepted), NaN, out-of-range velocity, JSON reward schema, no agent-visible grader files, score arithmetic `11/12`. Integration: launch images, verify no network/host path, run golden/broken controllers, and confirm repeatable scores from pinned images. RLE-Bench defines a task-family generation and reward-file contract whose environment pins and verifier container models vary by family; preserve those distinctions when adapting it.
