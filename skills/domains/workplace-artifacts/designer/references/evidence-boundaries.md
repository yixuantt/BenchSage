# Evidence boundaries and provenance

## Domain coverage

This domain covers 90 workplace-artifact, interactive-service, skill-persistence, and generated task-family benchmarks mapped in [source provenance](source-provenance.md). Detailed procedures in the sub-skills draw on representative upstream architectures including SkillsBench (`2602.12670`), OmegaUse-OfficeVal (`2607.27155`), ClawProBench (`2608.22510`), PAST-Bench (`2608.04003`), Knowledge-Gated Task-Construction (`2608.30322`), SkillGym (`2609.37539`), GDPevo, AutoDataBench, AgentStream, Long-Horizon-Terminal-Bench, RestoreBench, Analog-DB, CheatBench, ModularRSI, PCBWorld-Bench, DevAI, and IPC-Bench.

## Pinned upstream references

Representative pinned commits include [SkillsBench](https://github.com/benchflow-ai/skillsbench/tree/9a1f4dd5f7659f75707435da3ce854b6e48321d1) (`9a1f4dd5f7659f75707435da3ce854b6e48321d1`), which defines a native task package (`task.md`, `environment`, `oracle/solve.sh`, `verifier/test.sh`, `test_outputs.py`), `bench tasks check`, and Docker/Modal execution backends; [ClawProBench](https://github.com/suyoumo/ClawProBench/tree/c4b8395854fe0752eef435b44f140366efd44d8e) (`c4b8395854fe0752eef435b44f140366efd44d8e`); and [PAST-Bench](https://github.com/Gen-Verse/PAST-Bench/tree/f8223517ae7491e776b69793d9f11e9d074ab42e) (`f8223517ae7491e776b69793d9f11e9d074ab42e`). All recorded repository URLs and commit SHAs across the 90 sources appear in [source provenance](source-provenance.md).

## Version conflicts and repository gaps

Keep versioned upstream conventions distinct. In SkillsBench, current task frontmatter uses `sandbox:` while older contribution/template files use `environment:`; current task schema is version `1.3` while a sanity sample uses `1.0`; and the README lists Modal as the default runner whereas the integration script uses Daytona and Docker serves as the local backend. Do not merge those into a single default. OmegaUse-OfficeVal uses task-specific verifier modules with separate COM and static-OOXML paths and at least one rubric extension mismatch, without a shared rule DSL. PAST-Bench's multi-episode family schema is specialized for cross-session persistence and should not be imposed on single-episode artifact tasks. SkillGym's README describes a Harbor-formatted package, but its repository contains no complete task record, builder implementation, CLI, or verifier runner. AutoLab/EdgeBench (`2609.35236`) is a placeholder README-only repository with no released workflow. See [source provenance](source-provenance.md) for per-benchmark coverage and gaps.

Worked examples and helper scripts in this domain are self-contained synthetic teaching fixtures rather than upstream benchmark code; they do not ship a production sandbox, Office binary parser, GUI runtime, or live LLM judge. Verify exact repository revisions, documentation, licenses, dependencies, and dataset availability before adapting an upstream pipeline.
