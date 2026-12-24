# Domain method routing

Use this table to route a benchmark request to a domain package. Start from the four-phase spine in [../SKILL.md](../SKILL.md) — plan → plan-review → build → verify — whose contracts live in [../contracts/](../contracts/). On conflicts: domain packages win on method specifics; the spine contracts win on package shape and the executed review floor.

Start from the capability to measure, the intended task/environment, and the available raw material. Select the closest category below. Read its designer entrypoint when the measurement or task design is unsettled; its builder entrypoint when a design is ready to implement; its verifier track for the method-specific checks on top of the spine's executed floor.

Category names are provisional routing aids. Follow each package’s actual scope and method choices. For mixed tasks, select a primary category and compose a relevant subskill from another category only when its assumptions, interfaces and scoring semantics fit the design.

| Benchmark type | Typical request | Design | Build | Verify |
|---|---|---|---|---|
| workplace-artifacts | Office documents, spreadsheets, presentations and workplace deliverables | [Designer](workplace-artifacts/designer/SKILL.md) | [Builder](workplace-artifacts/builder/SKILL.md) | [Verifier](workplace-artifacts/verifier/SKILL.md) |
| gui | Desktop/mobile GUI perception, action and stateful application tasks | [Designer](gui/designer/SKILL.md) | [Builder](gui/builder/SKILL.md) | [Verifier](gui/verifier/SKILL.md) |
| software-engineering | Code changes, debugging, repository tasks and software validation | [Designer](software-engineering/designer/SKILL.md) | [Builder](software-engineering/builder/SKILL.md) | [Verifier](software-engineering/verifier/SKILL.md) |
| security | Security evaluation, adversarial tasks and defensive workflows | [Designer](security/designer/SKILL.md) | [Builder](security/builder/SKILL.md) | [Verifier](security/verifier/SKILL.md) |
| robotics | Embodied interaction, control and physical or simulated environments | [Designer](robotics/designer/SKILL.md) | [Builder](robotics/builder/SKILL.md) | [Verifier](robotics/verifier/SKILL.md) |
| scientific-computing | Scientific numerical tasks, simulation and computational workflows | [Designer](scientific-computing/designer/SKILL.md) | [Builder](scientific-computing/builder/SKILL.md) | [Verifier](scientific-computing/verifier/SKILL.md) |
| memory-dialogue | Memory, personalization, multi-turn dialogue and interaction protocols | [Designer](memory-dialogue/designer/SKILL.md) | [Builder](memory-dialogue/builder/SKILL.md) | [Verifier](memory-dialogue/verifier/SKILL.md) |
| multimodal | Tasks combining visual, audio, video or other modalities | [Designer](multimodal/designer/SKILL.md) | [Builder](multimodal/builder/SKILL.md) | [Verifier](multimodal/verifier/SKILL.md) |
| web-search | Information retrieval, search and evidence-grounded answers | [Designer](web-search/designer/SKILL.md) | [Builder](web-search/builder/SKILL.md) | [Verifier](web-search/verifier/SKILL.md) |
| clinical | Clinical-domain benchmark design, data and evaluation procedures | [Designer](clinical/designer/SKILL.md) | [Builder](clinical/builder/SKILL.md) | [Verifier](clinical/verifier/SKILL.md) |
| research | Research assistance, investigation and scientific discovery workflows | [Designer](research/designer/SKILL.md) | [Builder](research/builder/SKILL.md) | [Verifier](research/verifier/SKILL.md) |
| games | Game environments, strategic interaction and rule-based evaluation | [Designer](games/designer/SKILL.md) | [Builder](games/builder/SKILL.md) | [Verifier](games/verifier/SKILL.md) |
| tool-use | Tool/API interaction, orchestration and executable task contracts | [Designer](tool-use/designer/SKILL.md) | [Builder](tool-use/builder/SKILL.md) | [Verifier](tool-use/verifier/SKILL.md) |
| browser | Stateful browser navigation, website interaction and web task environments | [Designer](browser/designer/SKILL.md) | [Builder](browser/builder/SKILL.md) | [Verifier](browser/verifier/SKILL.md) |
| markets | Market environments, trading, economic decisions and simulations | [Designer](markets/designer/SKILL.md) | [Builder](markets/builder/SKILL.md) | [Verifier](markets/verifier/SKILL.md) |

## Use the selected skills

1. Establish the measurement goal and resolve the design decisions using the relevant designer methods and references.
2. Pass the resulting design, unresolved choices and invariants to the matching builder workflows.
3. Before admitting tasks into the benchmark, apply the domain's verifier track for the method-specific checks, on top of the spine verifier's executed floor (reference through the production path, a plausible wrong control that fails, protected assets inaccessible).
4. Read supporting references when the selected method requires their schemas, tradeoffs or examples. Use bundled scripts only within their documented scope.
5. Preserve source-specific assumptions and scope boundaries when adapting a method to a new benchmark.
