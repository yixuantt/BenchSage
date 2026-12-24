# Worked design: scout-and-carrier cooperative delivery

**Authored synthetic teaching case.** Initial request: “Can two heterogeneous mobile robots coordinate a delivery when one sees the route and the other can carry the payload?”

## Choice and contract

The unit is one 2-agent team episode. Scout has a wide camera but no gripper; carrier has a gripper but a narrow camera and must transport a 0.5 kg box. The destination route contains a visually marked but traversable detour. The task requires scout to observe a blocked-looking corridor, communicate “clear after marker B” or a waypoint sequence, while carrier performs pickup/navigation/drop. A solo control (carrier alone) tests whether the scout matters. A centralized planner with both observations is an oracle control, not the target decentralized condition.

Each agent receives its own RGB image, pose and previous action; scout receives a partial topological map, carrier does not. Communication is a single text message ≤100 characters per simulation second, delivered next tick without hidden state. Each agent outputs `move(v,w)`, `stop`, `pickup`, `drop`, or `message(text)`. Simulator runs at 10 Hz; each action is held one tick. Reset sets both robot poses, payload and human-free map from one seed atomically. Episode ends on stable box-at-goal for 20 ticks, unsafe collision, or 600 ticks. Carrier box drop is a task failure but not safety violation unless it enters a restricted zone.

Train on 40 route layouts and 8 partner policy versions, dev on 10 layouts/4 partners; test on 20 held-out layouts and 4 held-out scout/carrier partner policies. Every candidate is cross-played with the same partner set. Include no-message and solo-carrier ablations. Report team completion, collisions, time, messages, payload drops, and contribution ratio (fraction of required task stages completed by each role). Do not collapse into an overall score until units/weights are justified.

## Record and scoring

```json
{"episode_id":"delivery-test-003","seed":3303,"team":[{"agent_id":"scout","role":"scout","profile":"wide_rgb_topomap_v1"},{"agent_id":"carrier","role":"carrier","profile":"narrow_rgb_gripper_v1"}],"goal":"deliver_box_to_pad_2","message_limit_chars":100,"tick_hz":10,"max_ticks":600,"partner_set":"heldout_partner_v2"}
```

Private grader holds goal pose, allowed corridor polygon and payload identity. Team success is true only if payload center lies within 0.15 m of pad center for 20 consecutive ticks and remains supported. A robot collision with a wall is diagnostic; contact with another robot above 1 N is safety event. Primary output is per-partner-set SR with numerator/denominator; secondary metrics are completion ticks, message count, collision rate and role contribution. Report each cross-play cell and an unweighted mean over partner policies.

Normal: scout messages the clear route, carrier delivers; success. Boundary: carrier arrives and parks itself but never retrieves the box; failure even though one robot reaches the pad. Another boundary: scout discovers route but message is 105 characters; message rejected and counted invalid, team may recover with later message. If message parsing is untrusted natural language, retain raw text and define truncation/encoding before run.

## Handoff

Builder must implement atomic team reset, independent observations, delayed bounded messaging, shared tick, hidden goal predicate, partner cross-play, contribution log and solo/no-message/centralized controls. The reference task is a method example, not evidence of a validated cooperation benchmark.
