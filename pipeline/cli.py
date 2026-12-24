"""CLI entry point; preparation never launches an agent."""

import argparse
import json
from pathlib import Path

from .controller import Controller, PACKAGE, initialize
from .storage import read_json


def main(argv=None):
    parser = argparse.ArgumentParser(description="Construct benchmarks with Planner, Plan Reviewer, Builder and Verifier agents")
    commands = parser.add_subparsers(dest="action", required=True)
    prepare = commands.add_parser("prepare", help="Save immutable inputs; do not invoke agents")
    prepare.add_argument("--prompt", type=Path, required=True)
    prepare.add_argument("--run-dir", type=Path, required=True)
    prepare.add_argument("--condition", choices=("with", "without"), default="with")
    prepare.add_argument("--config", type=Path, help="JSON backend and budget settings")
    prepare.add_argument("--skills-root", type=Path, default=PACKAGE.parent / "skills")
    execute = commands.add_parser("run", help="Launch or resume a previously prepared pipeline")
    execute.add_argument("run_dir", type=Path)
    execute.add_argument("--retry", action="store_true", help="Explicitly retry after blocked or harness_error")
    execute.add_argument("--turn-timeout-seconds", type=int, default=None,
                         help="Override the frozen per-turn timeout for this launch (operational knob; does not rewrite inputs)")
    preflight = commands.add_parser("preflight", help="Check dependencies and role permissions without model calls")
    preflight.add_argument("run_dir", type=Path)
    finalize = commands.add_parser("finalize-report", help="Publish a saved Verifier acceptance without agent calls")
    finalize.add_argument("run_dir", type=Path)
    inspect = commands.add_parser("status", help="Read saved status without launching agents")
    inspect.add_argument("run_dir", type=Path)
    stop = commands.add_parser("stop", help="Request a stop; child processes are terminated by the controller")
    stop.add_argument("run_dir", type=Path)
    cleanup = commands.add_parser("docker-cleanup", help="Remove this run's broker-owned Docker resources under the controller lock")
    cleanup.add_argument("run_dir", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "prepare":
            config = read_json(args.config) if args.config else {}
            if not isinstance(config, dict):
                raise ValueError("Configuration must be a JSON object")
            path = initialize(args.run_dir, args.prompt, args.condition, config, args.skills_root)
            print(f"Prepared: {path}. No agents were launched.")
            return 0
        root = args.run_dir.expanduser().resolve()
        if args.action == "docker-cleanup":
            from .docker_broker import cleanup_run
            print(json.dumps({"cleaned_roles": cleanup_run(root)}))
            return 0
        if args.action == "status":
            print(json.dumps(read_json(root / "state.json"), indent=2))
            return 0
        if args.action == "stop":
            if not (root / "state.json").is_file():
                raise ValueError("Not a prepared run directory")
            (root / "STOP").touch()
            print(f"Stop requested: {root}")
            return 0
        if args.action == "preflight":
            report = Controller(root).check_environment()
            print(json.dumps({"required_ready": report["required_ready"], "baseline_ready": report["baseline_ready"],
                              "required_failures": report["required_failures"], "model_calls": 0}, indent=2))
            return 0 if report["required_ready"] else 3
        controller = Controller(root, turn_timeout_override=getattr(args, "turn_timeout_seconds", None))
        if getattr(args, "turn_timeout_seconds", None):
            print(f"turn_timeout_seconds override: {args.turn_timeout_seconds} "
                  f"(frozen inputs: {read_json(root / 'inputs/config.json').get('turn_timeout_seconds', 'default')})")
        status = controller.finalize_report() if args.action == "finalize-report" else controller.run(retry=args.retry)
        state = read_json(root / "state.json")
        print(f"{status}: {state['message']}")
        return {"accepted": 0, "harness_error": 2, "blocked": 3, "refinement_limit": 4,
                "turn_limit": 5, "plan_refinement_limit": 6, "paused": 130}.get(status, 2)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Pipeline error: {error}")
        return 2
