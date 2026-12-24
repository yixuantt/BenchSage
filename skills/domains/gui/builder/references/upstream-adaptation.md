---
name: gui-upstream-adaptation-notes
description: Implementation patterns and version caveats for adapting GUI benchmark repositories such as AndroidWorld and OSWorld.
---

# Upstream adaptation notes

Upstream GUI benchmark repositories evolve across commits and often differ between README quickstarts and task-loader internals. Pin an exact commit revision and verify setup, reset, and schema behavior against that checkout before adapting tasks.

## AndroidWorld: task-class route

**Task-class architecture (`2405.14573`).** Tasks are implemented as Python classes (commonly subclassing `TaskEval`) with class-level `complexity`, `app_names`, `schema`, `template`, and `generate_random_params()`. For example, `ContactsAddContact` inherits a contact validator, clears contacts on initialization, generates name/number parameters, and checks persistent contacts state. Information-retrieval tasks are stored in `proto/tasks.textproto` and instantiated from typed fields and success criteria. Validators check SQLite databases, filesystem paths, contacts, and device settings. Suite identity is a registered Python class, and task reset restores emulator state and per-app data snapshots. Step budgets follow `int(10 * complexity)` with seeded parameter combinations, and episode success depends on both evaluator checks and the agent's completion signal. Note that `TaskEval` JSON schema validation is skipped in some revisions and phone tasks are disabled for flakiness; verify both on your pinned commit.

**Public repository setup.** The [AndroidWorld README](https://github.com/google-research/android_world) specifies a live Android emulator across 116 hand-crafted tasks with dynamically generated parameter variants, using an AVD Pixel 6 / API 33 setup, emulator gRPC port 8554, Python 3.11+, `minimal_task_runner.py --task=ContactsAddContact`, and `run.py --suite_family=android_world`. `--perform_emulator_setup` performs one-time app installation and supports checkpoint resumption; Docker support is marked experimental.

**Adaptation sequence.** Define the task class and deterministic verifier with an offline fixture first. Register the class and run explicit parameter-schema validation rather than assuming `TaskEval` enforces it. Run initialization twice with the same seed, confirm a fixed clock and clean reset snapshots, test expected-pass and near-miss states, and then expose the `Environment` adapter with the task oracle excluded from observations.

## OSWorld: per-task JSON route

**Task JSON architecture (`2404.07972`).** Each task is a JSON record indexed by domain and ID with fields `id`, `snapshot`, `instruction`, ordered setup `config`, `related_apps`, `evaluator` (`postconfig`, `func`, `conj`, `result`, optional `expected`/`options`), and network flags. Setup operations create initial VM state; result getters pull agent-side files or settings; expected getters load rules or gold artifacts; and metric functions compare them (new metrics and getters require explicit package exports). Suite membership lives in separate JSON registries. In several revisions, per-task `snapshot` is ignored during task reset in favor of the constructor snapshot while task `config` materializes task-specific state, `trajectory` replay setup is unimplemented, evaluator list lengths must match, and provider reset behavior varies across backends. Confirm that your selected checkout's loader actually consumes every JSON field you populate.

**Public repository setup.** The [OSWorld README](https://github.com/xlang-ai/OSWorld) highlights `OSWorld-Verified` updates (2025-07-28) for current comparisons and lists Python `>=3.10`, `requirements.txt`, and VMware/VirtualBox/Docker providers; check both `requirements.txt` and `pyproject.toml`/lockfiles on your pinned commit so the dependency floor is unambiguous.

**Adaptation sequence.** Inspect the pinned checkout's JSON schema, task loader, reset path, getter/metric registry, and suite index. For each new task: create initial assets → create evaluator gold → run reset twice → run known-success and near-miss fixtures → add the suite ID → verify the serialized result. When porting to another harness, translate the semantics of setup, result, and expected getters rather than copying field names verbatim, and keep shell, cloud-file, and browser-debugging endpoints outside the participant surface unless explicitly tested.

## Cross-project version and licensing rules

- Capture the exact commit SHA on checkout and review its `LICENSE` file; a repository code license does not automatically cover provider-hosted datasets, screenshots, app APKs, or third-party submodules.
- Several upstream repositories omit evaluation layers: Mobile-Eval (`2401.16158`) omits automated grading code, LlamaTouch (`2404.16054`) keeps its on-device evaluator in external components, and GUITAR (`2609.34113`) ships state-transition graph construction and relabeling without an evaluation entry point. Author or supply any missing layer explicitly.
- Revalidate Hugging Face cache paths and cloud-hosted task assets against official dataset terms before downloading or redistributing benchmark assets.
