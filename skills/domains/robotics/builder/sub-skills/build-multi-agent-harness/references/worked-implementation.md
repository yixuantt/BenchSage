# Worked implementation: scout-and-carrier delivery trace

Paired design: [scout-and-carrier](../../../../designer/sub-skills/multi-agent-cooperation/references/worked-design.md). Proposed implementation schema:

## Input, synchronization and step

Public episode row includes `episode_id`, one seed, team specs, goal alias, 600 tick budget and 100-character message cap. Private grader holds pad pose, box instance, restricted zone and collision threshold. `reset_team(seed=3303)` initializes both robots and box, then returns separate observations: scout `{rgb, topomap, pose}` and carrier `{rgb_narrow, pose, gripper}`. Test by placing a sentinel secret in carrier-private state and asserting it never appears in scout serialization.

At each 10 Hz tick, collect one action per active agent. Validate both before stepping. If either is invalid, apply the specified policy (here: invalid agent holds still for one tick while valid teammate acts) and increment per-agent invalid count. Messages are accepted only at ≤100 Unicode characters; longer messages are rejected, cost one communication attempt and do not reach receiver. Then advance physics exactly one tick, deliver accepted messages at next tick, and log both public observations. If an agent fails, replace its command by `stop` and keep episode until team timeout; preserve failure flag.

## Worked run

Tick 0: both at start, box at pickup. Scout sees detour; carrier does not. Tick 1 scout sends “go to marker B then turn east” (29 chars); delivery at tick 2. Carrier navigates, picks box at tick 42, places it at pad by tick 107. Grader finds box within 0.15 m and supported 20 ticks through tick 127: team success true, 127/600 ticks, one valid message, zero collisions. Role contribution records scout route observation/message and carrier pickup/transport/drop.

Boundary: scout sends 101 characters; receiver gets no message and `message_rejected=1`. At tick 6 the scout agent times out; its future action is hold/stop but carrier continues. If delivery eventually fails, termination is `timeout_with_agent_failure`, not missing output. If reset initializes carrier at tick 0 and scout at tick 1, the synchrony assertion fails episode setup before agent invocation and labels environment invalid.

## Results and checks

```json
{"episode_id":"delivery-test-003","team_success":true,"ticks":127,"messages_accepted":1,"messages_rejected":0,"agent_failures":[],"unsafe_events":0,"contribution":{"scout":["route_observation","message"],"carrier":["pickup","transport","drop"]}}
```

Offline checks verify 100 chars accepted/101 rejected, delayed delivery semantics, atomic initial ticks and required support duration. Integration requires simulator and partner implementations. Compare with the no-message and carrier-only baselines from the design; this example's one rollout is not a benchmark result.
