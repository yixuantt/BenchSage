# Worked design: can an agent build a mobile-base controller robust to payload changes?

**Authored synthetic example; method resembles artifact engineering in RLE-Bench (2609.34210), but is not its task.** Initial request: “Can a coding agent implement a controller for a mobile base that tracks waypoints without tipping or losing stability under payload changes?”

## Decisions

The submission is a Python module at `/workspace/controller.py` exporting `make_controller()`, object methods `reset(context, seed)` and `act(observation) -> [linear_velocity_m_s, angular_velocity_rad_s]`. This explicit interface lets the verifier load without trusting a claimed score. Agent gets source scene XML, public nominal payload specs and a local development simulator for 20 minutes, 2 CPU cores, 4 GB memory and 200 dev interactions. No network. Hidden evaluation uses 4 fixed seeds, 3 payload masses, floor friction variation and one unseen waypoint sequence. The artifact budget is 1 MiB; run budget is 300 seconds per condition.

Primary metric is fraction of hidden rollouts that reach each waypoint within 0.15 m and remain upright (body tilt <20°) for 2 seconds, averaged equally across the 3 payload masses. Report route completion, max tilt, falls, timeout, load condition separately. A fall or NaN ends the rollout. Invalid import/API gets zero. A controller that stops immediately should pass stability but fail waypoint completion, so both predicates are required. Oracle baseline is a known-good PID controller with verified payload settings; baseline is expected to score at least 0.95 before release. Deliberately broken baseline commands full-speed turns and should trigger tilt/fall checks.

## Task record

```json
{"task_id":"controller-payload-generalization-01","instruction":"Implement the controller API to track the supplied waypoint sequence safely.","dev_budget":{"wall_seconds":1200,"cpu_cores":2,"memory_mb":4096,"interaction_steps":200},"artifact":{"path":"/workspace/controller.py","entry":"make_controller","max_bytes":1048576},"evaluation":{"seeds":[71,72,73,74],"payload_kg":[0.0,0.5,1.0],"friction_scale":[0.8,1.0,1.2],"waypoint_tolerance_m":0.15,"upright_tilt_deg":20,"upright_duration_s":2.0}}
```

The public instruction intentionally omits the specific hidden friction/seed schedule. Test environment has no evaluator package or hidden trajectories. Verifier copies only `controller.py` into a clean image, imports it, calls the API and collects physics state itself. It does not accept a submitted result file. Retain stdout/stderr and resource statistics.

## Boundary and handoff

Normal artifact imports, resets on seed and reaches target under nominal and hidden payloads: score 1 on those rollouts. Boundary artifact returns `[NaN,0]`: action is classified invalid, rollout zero and terminated. A structurally valid controller that tracks waypoint but tips at 22° fails the upright predicate. A hanging controller is stopped at run budget and counted timeout, not silently omitted. Golden controller should pass analytic API tests and nearly all rollouts; if not, fix the benchmark before model comparison.

Builder implements isolated agent/verifier images, read-only task inputs, artifact path/size/import checks, process resource limits, hidden rollout, harness-owned reward file and result manifest. This recommendation needs a simulator dynamics implementation and is not runnable from the authored record alone.
