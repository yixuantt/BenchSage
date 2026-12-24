# Implementation patterns and evidence limits

Upstream web-search benchmarks span encrypted releases, external search APIs, private test splits, and paper-only generation algorithms. Verify dataset access, licenses, and pinned commits before adapting an upstream pipeline.

## Resource acquisition

Use [source-provenance.md](../../designer/references/source-provenance.md) to identify upstream repository URLs, then inspect the upstream repository for named file paths, dependencies, endpoints, and failure modes. Repository links point to repo roots rather than verified direct download URLs. Upstream resource patterns include BrowseComp's hard-coded Azure CSV URL, Hugging Face dataset references for some projects, MS MARCO V2.1, Wikipedia dumps/KILT, SerpAPI/Firecrawl-based construction, Playwright page caches, and project-specific model/tool servers. Verify current location, release commit, license, and access before a run. Avoid substituting a live web crawl for a versioned benchmark corpus.

For example, RAVine's README names five Hugging Face datasets and `python download.py`; the names and environment are listed in [build-corpus-to-compositional-tasks](../sub-skills/build-corpus-to-compositional-tasks/SKILL.md). InteractComp's README gives a JSONL example/path and a configurable `python run_benchmark.py --config ...` run, plus a Serper key requirement; see [build-interactive-environment-execution](../sub-skills/build-interactive-environment-execution/SKILL.md). Pin a commit before relying on upstream documentation.

## Record lineage and protection

Use separate directories/tables for raw input, normalized evidence, task candidate, reviewed task, model submission and score. Link rows with immutable IDs and checksums. Assign splits before generating aliases/questions/derived examples. Keep answer, hidden context, rubric and canary out of visible prompts, tool corpus, browser cache where applicable, HTML reports and debug logs. Validate output renderers using a fake hidden answer so encryption or privacy errors are visible.

## Run adapters

Prefer a small local adapter around source interfaces: normalize reset/step/search results, but preserve backend-specific errors. Trace tool name, arguments, result IDs, timestamps, cache key, task/split, model/scaffold revision and terminal reason. Seed sampling and retries. For async/multi-agent designs record child-agent context boundaries; IBIS enforces child-agent context isolation, while search-agent count changes action opportunity and must be controlled.

## Grading and recovery

Store each metric's raw inputs and intermediate decision. Separate invalid task, invalid submission, incorrect answer, judge transport failure, unavailable page and tool failure. Batch retries only for typed transient failures, capped and logged. Common failure modes across upstream repositories include: CSV network coupling and silent missing fields in BrowseComp; cached/live mismatch and retrieval-index sensitivity in RAVine; judge stringency variance in VeriWeb; empty/unstable browser outputs; encrypted task handling; video keyframe/path mismatch; expensive multi-stage synthesis; and absent construction workflows in some repositories. Validate each against the selected source version rather than assume the hazard is universal.

## Claims and resource gaps

Paper descriptions do not guarantee released construction code. Examples: BrowseComp task mining is described in the paper but absent from `simple-evals`; WebShaper's expansion pipeline is absent from its repository; FORT-Searcher and SearchMaster provide algorithm descriptions without released implementations; Instruct2DS and DailyReport contain no construction or grading workflows; and Progressive Difficulty Enhancement (`2510.13913`) points to `facebookresearch/sam2` (video object segmentation) rather than a web-agent pipeline. The local synthetic helper demonstrates record/evidence validation and scoring only.
