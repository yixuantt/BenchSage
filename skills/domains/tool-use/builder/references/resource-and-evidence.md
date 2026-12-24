# Resource and evidence notes

Check license terms, branch revisions, dataset versions, and usage restrictions before adapting upstream tool-use resources.

## Upstream README interfaces

- **ToolBench (OpenBMB), source 2307.16789:** [public repository README](https://github.com/openbmb/toolbench) documents example API catalogs and demo prompts, with APIs such as OpenWeather and The Cat API, alongside RapidAPI and Google Drive/Tsinghua Cloud release locations.
- **TravelPlanner, source 2402.01622:** [public repository README](https://github.com/OSU-NLP-Group/TravelPlanner) documents local validation (`cd evaluation; python eval.py --set_type validation --evaluation_file_path ...`) and dataset loading with `load_dataset('osunlp/TravelPlanner','test')['test']`. It directs test evaluation to the official leaderboard and warns against reverse-engineering held-out test items.
- **τ-bench, source 2406.12045:** [public repository README](https://github.com/sierra-research/tau-bench) shows `pip install -e .` and `python run.py --agent-strategy tool-calling --env retail ...`, and notes that those airline/retail tasks are superseded by τ³-bench.
- **ToolSandbox, source 2408.04682:** [public repository README](https://github.com/apple/ToolSandbox) defines a Python `ScenarioExtension` with base scenario, messages, `tool_allow_list`, and snapshot constraints/milestones.

## Dataset and entrypoint caveats

- **ToolBench 2305.16504:** uses `python test.py --task <task> --version v0 --client_name ...` over `data/<task>/<version>/` with `examples/`, `functions/`, and `test.jsonl`. Data is not vendored in the repository, and its download script performs repository cloning and setup in addition to fetching data; inspect the script before running it.
- **Ask-before-Plan 2406.12639:** uses data loader `magicgh/Ask-before-Plan` and `environment.zip` from the README's Google Drive link. Extracting the CSV tree is mandatory before importing tool modules. Check the full-split hardcoded planning denominator and the two spellings of the trajectory-tuning path before adapting.
- **IndicBankBench 2609.29167:** fetches data via `hf download NPCI/IndicBankBench --repo-type dataset --local-dir ./data` with `INDICBANKBENCH_DATA` pointing to the dataset root; the case bank is distributed separately from the code repository.
- **TravelPlanner:** dataset and held-out test restrictions apply; use its validation split when reproducing its local evaluator.

When a resource is unavailable, do not invent a mirror or schema. Check the official repository or dataset page, inspect one small permitted sample, confirm license and split semantics, hash it, and update the design handoff before using it. If no official resource can be verified, use an explicitly synthetic fixture and narrow the claim.
