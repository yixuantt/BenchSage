"""Backend-independent, resumable Planner <-> Plan Reviewer -> Builder <-> Verifier state machine."""

import hashlib
import json
from pathlib import Path
import shutil
import sys
from string import Formatter

from .backends import AgentError, AgentRequest, make_backend
from .preflight import dependencies, inspect_environment
from .storage import (check_snapshot, fingerprint, freeze, freeze_report, local_artifact, local_file, lock, manifest,
                      now, read_json, write_json)

PACKAGE = Path(__file__).resolve().parent
PROMPTS = PACKAGE.parent / "prompt/roles"
ROLES = ("planner", "plan_reviewer", "builder", "verifier")
SKILL_ROLES = {role: role.replace("_", "-") for role in ROLES}
TEMPLATE_FIELDS = {
    "request_path", "skill_instruction", "handoff_dir", "plan_dir", "benchmark_dir",
    "feedback_instruction", "candidate_dir", "candidate_hash", "verification_dir",
    "plan_candidate_dir", "plan_candidate_hash", "plan_review_dir", "plan_review_report",
    "environment_instruction",
}
DEFAULT_CONFIG = {
    "backend": "codex", "command": ["codex"], "model": None, "reasoning_effort": None,
    "roles": {}, "sandbox": "workspace-write", "codex_config": [],
    "codex_isolation": True, "agent_network": False,
    "turn_timeout_seconds": 3600, "max_turns_per_stage": 6, "max_refinements": 12,
    "max_plan_refinements": 12,
    "preflight_command": None,
    "docker_broker": sys.platform == "darwin",
    # Opt-in escape hatch: permit run directories inside this repository or
    # another Git checkout. Safe only when the backend itself neutralizes
    # inherited project context (the DSH adapter disables skill discovery via
    # its profile patch); with the Codex backend this weakens isolation, and on
    # Linux it is rejected outright: the sandbox cannot mask a denied ancestor
    # checkout while creating deny targets inside the run directory.
    "allow_in_repo_run_dir": False,
    # Optional recovery knob for drafting stages (planner / builder): when a
    # stage exhausts its per-stage turn budget, advance only if its required
    # handoff artifacts already exist. Reviewer roles (plan_reviewer and
    # verifier) never advance without an explicit validated acceptance.
    "advance_on_turn_limit": False,
}


def controller_fingerprint():
    entries = {name: entry for name, entry in manifest(PACKAGE).items()
               if "__pycache__" not in Path(name).parts and not name.endswith((".pyc", ".DS_Store"))}
    return fingerprint(entries)


def render_role(template, values):
    """Replace named fields once; inserted content is never treated as a template."""
    for _, field, spec, conversion in Formatter().parse(template):
        if field is not None and (field not in TEMPLATE_FIELDS or spec or conversion):
            raise ValueError(f"Unknown or unsupported role prompt placeholder: {field!r}")
    return template.format(**values)


def object_schema(properties):
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


def array_schema(items):
    return {"type": "array", "items": items}


STRING = {"type": "string"}
STRINGS = array_schema(STRING)
HANDOFF_SCHEMA = object_schema({
    "status": {"type": "string", "enum": ["ready", "continue", "blocked"]},
    "summary": STRING, "artifacts": STRINGS, "limitations": STRINGS,
})
VERIFY_SCHEMA = object_schema({
    "decision": {"type": "string", "enum": ["accept", "revise", "blocked"]},
    "summary": STRING, "limitations": STRINGS, "feedback": STRINGS,
    "checks": array_schema(object_schema({
        "id": STRING, "required": {"type": "boolean"},
        "status": {"type": "string", "enum": ["pass", "fail", "not_run"]},
        "evidence": STRINGS,
    })),
})


def validate(value, schema, location="response"):
    """Validate the deliberately small protocol schema without third-party deps."""
    expected = schema["type"]
    python_type = {"object": dict, "array": list, "string": str, "boolean": bool}[expected]
    if not isinstance(value, python_type):
        raise ValueError(f"{location}: expected {expected}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{location}: invalid value {value!r}")
    if expected == "object":
        if set(value) != set(schema["required"]):
            raise ValueError(f"{location}: missing or unexpected fields")
        for key, child in value.items():
            validate(child, schema["properties"][key], f"{location}.{key}")
    if expected == "array":
        for index, child in enumerate(value):
            validate(child, schema["items"], f"{location}[{index}]")


def configuration(overrides):
    unknown = set(overrides) - set(DEFAULT_CONFIG)
    if unknown:
        raise ValueError(f"Unknown configuration keys: {sorted(unknown)}")
    config = {**DEFAULT_CONFIG, **overrides}
    for key in ("codex_isolation", "agent_network", "docker_broker", "allow_in_repo_run_dir",
                "advance_on_turn_limit"):
        if type(config[key]) is not bool:
            raise ValueError(f"{key} must be boolean")
    if config["backend"] not in {"codex", "command"}:
        raise ValueError("Backend must be codex or command")
    if not isinstance(config["command"], list) or not config["command"] or any(
            not isinstance(x, str) or not x for x in config["command"]):
        raise ValueError("command must be a nonempty argv array; shell strings are not supported")
    if config["preflight_command"] is not None and (not isinstance(config["preflight_command"], list) or
            not config["preflight_command"] or any(not isinstance(x, str) or not x for x in config["preflight_command"])):
        raise ValueError("preflight_command must be a nonempty argv array or null")
    if config["sandbox"] not in {"read-only", "workspace-write"}:
        raise ValueError("Choose read-only or workspace-write sandbox")
    for key in ("turn_timeout_seconds", "max_turns_per_stage", "max_refinements", "max_plan_refinements"):
        if type(config[key]) is not int or config[key] < (0 if key in {"max_refinements", "max_plan_refinements"} else 1):
            raise ValueError(f"Invalid nonnegative budget: {key}")
    for key in ("model", "reasoning_effort"):
        if config[key] is not None and (not isinstance(config[key], str) or not config[key]):
            raise ValueError(f"{key} must be a nonempty string or null")
    if not isinstance(config["codex_config"], list) or any(
            not isinstance(x, str) or "=" not in x for x in config["codex_config"]):
        raise ValueError("codex_config must contain TOML key=value strings")
    if config["codex_isolation"] and any(option.split("=", 1)[0].strip().startswith(
            ("sandbox", "permissions", "default_permissions", "features", "skills", "mcp_servers",
             "project_doc", "model_instructions", "developer_instructions", "web_search"))
            for option in config["codex_config"]):
        raise ValueError("codex_config cannot override isolation boundaries")
    if not isinstance(config["roles"], dict) or set(config["roles"]) - set(ROLES):
        raise ValueError("roles must contain only planner, plan_reviewer, builder or verifier")
    for role, options in config["roles"].items():
        if not isinstance(options, dict):
            raise ValueError(f"Invalid options for {role}")
        if config["backend"] == "codex":
            if set(options) - {"model", "reasoning_effort"}:
                raise ValueError(f"Unknown Codex role options for {role}")
            for option in options.values():
                if option is not None and (not isinstance(option, str) or not option):
                    raise ValueError(f"Invalid Codex role option for {role}")
    return config


def initialize(run_dir, prompt_path, condition, config_overrides, skills_root):
    root = Path(run_dir).expanduser().resolve()
    repository = PACKAGE.parent
    config = configuration(config_overrides)
    in_repo = root == repository or root.is_relative_to(repository) or \
        any((parent / ".git").exists() for parent in [root, *root.parents])
    if in_repo and not config["allow_in_repo_run_dir"]:
        if root == repository or root.is_relative_to(repository):
            raise ValueError("Use a run directory outside the source repository to avoid inherited project context")
        raise ValueError("Run directory must not be inside another Git checkout")
    if in_repo and config["backend"] == "codex" and config["codex_isolation"] and sys.platform != "darwin":
        # The Linux sandbox masks the denied repository root with a read-only
        # tmpfs, then cannot create the deny-mask mount points that live inside
        # the run directory (private-runtime, skill dirs): bwrap fails with
        # "Can't mkdir ...: Read-only file system". Run outside any checkout.
        raise ValueError("Isolated Codex runs on Linux require a run directory outside every Git checkout")
    if root.exists():
        raise ValueError("Run directory already exists; choose a new directory")
    prompt = Path(prompt_path).read_bytes()
    if not prompt.strip():
        raise ValueError("User request is empty")
    if condition not in {"with", "without"}:
        raise ValueError("Condition must be with or without")
    for role in ROLES:
        template = (PROMPTS / f"{role}.md").read_text(encoding="utf-8")
        render_role(template, dict.fromkeys(TEMPLATE_FIELDS, "preflight"))
    skills_root = Path(skills_root).resolve()
    if condition == "with":
        for role in ROLES:
            local_file(skills_root, f"{SKILL_ROLES[role]}/SKILL.md")
    inputs = root / "inputs"
    inputs.mkdir(parents=True)
    (inputs / "user-request.txt").write_bytes(prompt)
    shutil.copytree(PROMPTS, inputs / "prompts")
    if condition == "with":
        manifest(skills_root)  # Reject external links before copying any library.
        shutil.copytree(skills_root, inputs / "skills",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"))
    write_json(inputs / "config.json", config)
    write_json(inputs / "handoff.schema.json", HANDOFF_SCHEMA)
    write_json(inputs / "verification.schema.json", VERIFY_SCHEMA)
    for role in ROLES:
        (root / "workspaces" / role).mkdir(parents=True)
    (root / "workspaces/planner/handoff").mkdir()
    (root / "workspaces/builder/benchmark").mkdir()
    (root / "frozen").mkdir()
    if config["backend"] == "codex" and config["codex_isolation"] and config["docker_broker"]:
        from .docker_broker import prepare_client
        prepare_client(inputs)
    entries = manifest(inputs)
    write_json(root / "inputs.manifest.json", {"sha256": fingerprint(entries), "entries": entries})
    write_json(root / "metadata.json", {
        "protocol_version": 1, "created_at": now(), "condition": condition,
        "request_sha256": hashlib.sha256(prompt).hexdigest(),
        "controller_sha256": controller_fingerprint(),
        "skill_snapshot_sha256": fingerprint(manifest(inputs / "skills")) if condition == "with" else None,
        "isolation": "Codex private HOME/CODEX_HOME, disabled host discovery, verified zero enabled skills, "
                     "and scoped filesystem permissions" if config["backend"] == "codex" and config["codex_isolation"]
                     else "Uncertified; external adapter or legacy CLI owns isolation",
    })
    write_json(root / "state.json", {
        "status": "prepared", "phase": "planner", "round": 0, "plan_round": 0, "stage_turns": 0,
        "sessions": dict.fromkeys(ROLES), "pending_turn": None, "attempt_count": 0,
        "feedback": None, "candidate": None, "candidate_sha256": None,
        "plan_feedback": None, "plan_candidate": None, "plan_candidate_sha256": None,
        "approved_plan": None, "plan_review": None,
        "environment_report": None, "plan_environment_report": None, "preflight_count": 0,
        "message": "Prepared; no agent has been launched", "retry_note": None, "updated_at": now(),
    })
    return root


class Controller:
    def __init__(self, root, turn_timeout_override=None):
        self.root = Path(root).resolve()
        self.config = configuration(read_json(self.root / "inputs/config.json"))
        # Operational override only: the frozen inputs stay untouched; the
        # launch log records when an override was applied.
        if turn_timeout_override:
            self.config["turn_timeout_seconds"] = int(turn_timeout_override)
        self.state = read_json(self.root / "state.json")
        self.backend = make_backend(self.config)

    def save(self, **updates):
        self.state.update(updates)
        self.state["updated_at"] = now()
        write_json(self.root / "state.json", self.state)

    def event(self, kind, **fields):
        with (self.root / "events.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"at": now(), "event": kind, **fields}) + "\n")

    def note_controller_change(self):
        metadata = read_json(self.root / "metadata.json")
        current = controller_fingerprint()
        if metadata["controller_sha256"] != current:
            self.event("controller_changed", prepared=metadata["controller_sha256"], current=current)

    def integrity(self):
        check_snapshot(self.root / "inputs")
        frozen = self.root / "frozen"
        receipts = list(frozen.glob("plan.manifest.json"))
        receipts += list(frozen.glob("plans/round-*/plan.manifest.json"))
        receipts += list(frozen.glob("plan-reports/*.manifest.json"))
        receipts += list(frozen.glob("candidates/round-*/benchmark.manifest.json"))
        receipts += list(frozen.glob("reports/*.manifest.json"))
        receipts += list(frozen.glob("environment/*.manifest.json"))
        for receipt in receipts:
            artifact = receipt.with_name(receipt.name.removesuffix(".manifest.json"))
            check_snapshot(artifact)

    def preflight(self, declaration=None):
        number = self.state.get("preflight_count", 0) + 1
        self.save(preflight_count=number)
        source = self.root / "preflight" / f"check-{number:04d}"
        report = inspect_environment(self.root, self.config, source, declaration)
        destination = self.root / "frozen/environment" / source.name
        freeze(source, destination)
        key = "environment_report" if declaration is None else "plan_environment_report"
        self.save(**{key: str(destination.relative_to(self.root))})
        self.event("environment_preflight", kind_of_check="startup" if declaration is None else "plan",
                   report=str(destination.relative_to(self.root)), baseline_ready=report["baseline_ready"],
                   required_ready=report["required_ready"], model_calls=0)
        return report

    def check_environment(self):
        """Explicit diagnostic entry point; never invoke agents or retry a stage."""
        with lock(self.root):
            self.state = read_json(self.root / "state.json")
            self.integrity()
            candidate = self.state.get("plan_candidate")
            return self.preflight(dependencies(self.root / candidate) if candidate else None)

    def prompt(self, role):
        root, state = self.root, self.state
        verification = self.verification_dir()
        if role == "verifier":
            verification.mkdir(parents=True, exist_ok=True)
        skills = root / "inputs/skills"
        skill_instruction = (
            f"Before doing the work, read and apply the role skill at {skills / SKILL_ROLES[role] / 'SKILL.md'}. "
            "Follow its routing to the domain skills and supporting resources needed for this request."
            if skills.exists() else "No role skill library is supplied."
        )
        feedback = state["plan_feedback"] if role == "planner" else state["feedback"]
        round_number = state["plan_round"] if role in {"planner", "plan_reviewer"} else state["round"]
        initial_instruction = "This is the initial planning round." if role == "planner" else "This is the initial construction round."
        feedback_instruction = (
            f"This is revision round {round_number}. Read the previous review report and "
            f"structured feedback in {root / feedback}. Repair the reported defects and record "
            "what changed. Retain unresolved issues rather than declaring them fixed without evidence."
            if feedback else initial_instruction
        )
        plan_review = self.plan_review_dir()
        if role == "plan_reviewer":
            plan_review.mkdir(parents=True, exist_ok=True)
        template = (root / "inputs/prompts" / f"{role}.md").read_text(encoding="utf-8")
        prompt = render_role(template, {
            "request_path": root / "inputs/user-request.txt", "skill_instruction": skill_instruction,
            "handoff_dir": root / "workspaces/planner/handoff", "plan_dir": root / "frozen/plan",
            "benchmark_dir": root / "workspaces/builder/benchmark", "feedback_instruction": feedback_instruction,
            "candidate_dir": root / state["candidate"] if state["candidate"] else "Not yet built",
            "candidate_hash": state["candidate_sha256"], "verification_dir": verification,
            "plan_candidate_dir": root / state["plan_candidate"] if state["plan_candidate"] else "Not yet planned",
            "plan_candidate_hash": state["plan_candidate_sha256"], "plan_review_dir": plan_review,
            "plan_review_report": root / state["plan_review"] / "report.md" if state["plan_review"] else "Not yet reviewed",
            "environment_instruction": (
                f"Read the shared environment and budget observations at {root / (state.get('plan_environment_report') or state['environment_report']) / 'report.md'} "
                f"and report.json, plus the immutable configuration at {root / 'inputs/config.json'}. "
                "Host availability is not proof of role access. Choose a build feasible within the recorded stage and revision budgets. "
                "Report quantities chosen autonomously as design decisions; preserve the user's actual scope."
                if state.get("environment_report") else
                f"Construction budgets: {json.dumps({key: self.config[key] for key in ('max_turns_per_stage', 'turn_timeout_seconds', 'max_refinements', 'max_plan_refinements')})}. "
                "Environment has not yet been checked; do not claim dependencies are available.")})
        if state.get("retry_note"):
            prompt += f"\nPrevious attempt needs attention: {state['retry_note']}\nCorrect this issue in the current turn.\n"
        return prompt

    def verification_dir(self):
        return self.root / "workspaces/verifier" / f"round-{self.state['round']:03d}" / f"turn-{self.state['attempt_count']:04d}"

    def plan_review_dir(self):
        return self.root / "workspaces/plan_reviewer" / f"round-{self.state['plan_round']:03d}" / f"turn-{self.state['attempt_count']:04d}"

    def turn(self, role):
        state, root = self.state, self.root
        schema = VERIFY_SCHEMA if role in {"verifier", "plan_reviewer"} else HANDOFF_SCHEMA
        if state["pending_turn"]:
            turn_dir = root / state["pending_turn"]
            cached = turn_dir / "response.json"
            if cached.exists():
                self.integrity()
                response = read_json(cached)
                validate(response["result"], schema)
                return response["result"]
            # An interrupted attempt is retained, never overwritten. Retry resumes
            # its captured role session and consumes another stage turn.
            self.save(pending_turn=None)
        if state["stage_turns"] >= self.config["max_turns_per_stage"]:
            if self.config["advance_on_turn_limit"] and self.advance_past_turn_limit(role):
                return "advanced"
            self.save(status="turn_limit", message=f"{role} exceeded the stage turn budget")
            return None
        self.integrity()
        attempt = state["attempt_count"] + 1
        round_number = state["plan_round"] if role in {"planner", "plan_reviewer"} else state["round"]
        turn_dir = root / "turns" / f"{attempt:04d}-{role}-r{round_number:03d}"
        turn_dir.mkdir(parents=True)
        self.save(pending_turn=str(turn_dir.relative_to(root)), attempt_count=attempt,
                  stage_turns=state["stage_turns"] + 1)
        self.event("turn_started", role=role, round=round_number, turn=str(turn_dir.relative_to(root)))
        print(f"[{now()}] {role}: round {round_number}, turn {state['stage_turns']}", flush=True)
        request = AgentRequest(role, root / "workspaces" / role, self.prompt(role), schema,
                               state["sessions"][role], turn_dir, root / "STOP")
        try:
            response = self.backend.invoke(request)
        except AgentError as error:
            if error.session_id:
                state["sessions"][role] = error.session_id
                self.save()
            raise
        if not isinstance(response.session_id, str) or not response.session_id:
            raise ValueError("Missing role session identity")
        if response.session_id in [session for other, session in state["sessions"].items() if other != role]:
            raise ValueError("Different roles must use different sessions")
        state["sessions"][role] = response.session_id
        self.save()
        # Save even an invalid response for diagnostics, retaining the session ID.
        write_json(turn_dir / "response.json", {
            "session_id": response.session_id, "result": response.result, "usage": response.usage})
        self.integrity()
        validate(response.result, schema)
        self.event("turn_finished", role=role, round=round_number, summary=response.result["summary"])
        return response.result

    def finish_turn(self, **updates):
        self.save(pending_turn=None, retry_note=None, **updates)

    def advance_past_turn_limit(self, role):
        """Advance a drafting stage after the stage turn budget is exhausted.

        Used only when config advance_on_turn_limit is true. Advances solely on
        artifacts already saved in the role workspace; every override is
        recorded. Reviewer stages (plan_reviewer and verifier) never advance
        without their own validated acceptance.
        """
        state, root = self.state, self.root
        note = f"{role} reached the stage turn budget; advancing on existing artifacts"
        if role == "planner":
            artifact_root = root / "workspaces/planner/handoff"
            try:
                local_file(artifact_root, "plan.md")
                declaration = dependencies(artifact_root)
            except (OSError, ValueError, KeyError):
                return False
            destination = root / "frozen/plans" / f"round-{state['plan_round']:03d}" / "plan"
            receipt = freeze(artifact_root, destination)
            self.finish_turn(phase="plan_reviewer", stage_turns=0,
                             plan_candidate=str(destination.relative_to(root)),
                             plan_candidate_sha256=receipt["sha256"], plan_environment_report=None,
                             message=note)
            self.preflight(declaration)
        elif role == "builder":
            artifact_root = root / "workspaces/builder/benchmark"
            try:
                local_file(artifact_root, "BUILD.md")
            except (OSError, ValueError, KeyError):
                return False
            destination = root / "frozen/candidates" / f"round-{state['round']:03d}" / "benchmark"
            receipt = freeze(artifact_root, destination)
            self.finish_turn(phase="verifier", stage_turns=0, candidate=str(destination.relative_to(root)),
                             candidate_sha256=receipt["sha256"], message=note)
        else:
            return False
        self.event("turn_limit_override", role=role)
        return True

    def handoff(self, role, result):
        artifact_root = self.root / "workspaces" / role / ("handoff" if role == "planner" else "benchmark")
        for artifact in result["artifacts"]:
            local_artifact(artifact_root, artifact)
        if result["status"] == "blocked":
            self.finish_turn(status="blocked", message=result["summary"])
        elif result["status"] == "continue":
            self.finish_turn(message=result["summary"])
        elif role == "planner":
            local_file(artifact_root, "plan.md")
            dependencies(artifact_root)
            destination = self.root / "frozen/plans" / f"round-{self.state['plan_round']:03d}" / "plan"
            receipt = freeze(artifact_root, destination)
            self.finish_turn(phase="plan_reviewer", stage_turns=0,
                             plan_candidate=str(destination.relative_to(self.root)),
                             plan_candidate_sha256=receipt["sha256"], plan_environment_report=None,
                             message=result["summary"])
            self.preflight(dependencies(destination))
        else:
            local_file(artifact_root, "BUILD.md")
            destination = self.root / "frozen/candidates" / f"round-{self.state['round']:03d}" / "benchmark"
            receipt = freeze(artifact_root, destination)
            self.finish_turn(phase="verifier", stage_turns=0, candidate=str(destination.relative_to(self.root)),
                             candidate_sha256=receipt["sha256"], message=result["summary"])

    def verify(self, result, plan_review=False):
        state, root = self.state, self.root
        source = self.plan_review_dir() if plan_review else self.verification_dir()
        local_file(source, "report.md")
        ids = [check["id"] for check in result["checks"]]
        if any(not name.strip() for name in ids) or len(ids) != len(set(ids)):
            raise ValueError("Verification check IDs must be nonempty and unique")
        for check in result["checks"]:
            files = []
            for evidence in check["evidence"]:
                files.append(local_file(source, evidence, allow_empty=True))
            if check["status"] == "pass" and not check["evidence"]:
                raise ValueError(f"Passed check has no saved evidence: {check['id']}")
            if check["status"] == "pass" and not any(path.stat().st_size for path in files):
                raise ValueError(f"Passed check needs nonempty command/result or analytical context: {check['id']}")
        required = [check for check in result["checks"] if check["required"]]
        if result["decision"] == "accept" and (not required or any(
                check["status"] != "pass" for check in required)):
            raise ValueError("Acceptance requires demonstrated passing mandatory checks")
        if result["decision"] == "revise" and not result["feedback"]:
            raise ValueError("A revision decision must include actionable feedback")
        if plan_review and result["decision"] == "accept":
            report_path = state.get("plan_environment_report")
            if not report_path or not read_json(root / report_path / "report.json")["required_ready"]:
                raise ValueError("Plan acceptance requires passing role-level probes for every declared required tool; revise the plan or report a dependency blocker")
        candidate = state["plan_candidate"] if plan_review else state["candidate"]
        candidate_hash = state["plan_candidate_sha256"] if plan_review else state["candidate_sha256"]
        round_number = state["plan_round"] if plan_review else state["round"]
        write_json(source / "decision.json", {**result, "candidate": candidate,
                                              "candidate_sha256": candidate_hash,
                                              "review_kind": "plan" if plan_review else "benchmark"})
        destination = root / "frozen" / ("plan-reports" if plan_review else "reports") / f"round-{round_number:03d}-turn-{state['attempt_count']:04d}"
        freeze_report(source, destination)
        if plan_review:
            review = str(destination.relative_to(root))
            if result["decision"] == "accept":
                freeze(root / candidate, root / "frozen/plan")
                self.finish_turn(phase="builder", stage_turns=0, approved_plan=candidate,
                                 plan_review=review, message=result["summary"])
            elif result["decision"] == "blocked":
                self.finish_turn(status="blocked", plan_review=review, message=result["summary"])
            elif state["plan_round"] >= self.config["max_plan_refinements"]:
                self.finish_turn(status="plan_refinement_limit", plan_review=review,
                                 message="Plan refinement budget exhausted: " + result["summary"])
            else:
                self.finish_turn(phase="planner", plan_round=state["plan_round"] + 1,
                                 stage_turns=0, plan_feedback=review, plan_review=review,
                                 message=result["summary"])
            return
        if result["decision"] == "accept":
            self.finish_turn(status="accepted", phase="done", message=result["summary"])
        elif result["decision"] == "blocked":
            self.finish_turn(status="blocked", message=result["summary"])
        elif state["round"] >= self.config["max_refinements"]:
            self.finish_turn(status="refinement_limit", message="Refinement budget exhausted: " + result["summary"])
        else:
            self.finish_turn(phase="builder", round=state["round"] + 1, stage_turns=0,
                             feedback=str(destination.relative_to(root)), message=result["summary"])

    def finalize_report(self):
        """Recover a completed acceptance's publication; never invoke an agent."""
        with lock(self.root):
            self.state = read_json(self.root / "state.json")
            state = self.state
            self.note_controller_change()
            if state["status"] == "accepted":
                self.integrity()
                self.publish_result()
                return "accepted"
            if state["status"] != "harness_error" or state["phase"] != "verifier" or not state["pending_turn"]:
                raise ValueError("Finalization requires a completed Verifier acceptance with a publication error")
            turn_dir = local_artifact(self.root, state["pending_turn"])
            response_path = local_file(turn_dir, "response.json")
            response = read_json(response_path)
            validate(response["result"], VERIFY_SCHEMA)
            if response["result"]["decision"] != "accept" or response["session_id"] != state["sessions"]["verifier"]:
                raise ValueError("Finalization cannot change decisions or resume agents")
            # Original inputs, raw responses and frozen artifacts must remain
            # byte-identical; the recovery record binds the exact bytes reused.
            self.integrity()
            recovery_path = self.root / "report-finalization.json"
            recovery = {
                "at": now(), "original_state": dict(state),
                "candidate_sha256": state["candidate_sha256"],
                "response": str(response_path.relative_to(self.root)),
                "response_sha256": hashlib.sha256(response_path.read_bytes()).hexdigest(),
                "agent_calls": 0,
            }
            write_json(recovery_path, recovery)
            self.verify(response["result"])
            self.integrity()
            self.event("report_finalized", original_error=recovery["original_state"]["message"], agent_calls=0)
            self.publish_result()
            return state["status"]

    def run(self, retry=False):
        with lock(self.root):
            # Reload after acquiring the lock: another controller may have finished.
            self.state = read_json(self.root / "state.json")
            state = self.state
            self.note_controller_change()
            if state["status"] in {"accepted", "refinement_limit", "plan_refinement_limit", "turn_limit"}:
                self.integrity()
                self.publish_result()
                return state["status"]
            if state["status"] in {"blocked", "harness_error"} and not retry:
                raise ValueError("Run needs attention; correct the dependency then explicitly use --retry")
            if (self.root / "STOP").exists():
                self.save(status="paused", message="STOP marker exists; remove it before resuming")
                self.publish_result()
                return "paused"
            if retry and state["status"] == "harness_error":
                # Invalid completed output cannot be reused. Keep its receipt and
                # ask the same role to continue with protocol-error feedback.
                self.save(pending_turn=None)
            previous_error = state["message"] if retry else None
            self.save(status="running", retry_note=previous_error)
            try:
                self.integrity()
                report = (self.preflight() if not state.get("environment_report") or retry and state["attempt_count"] == 0 else
                          read_json(self.root / state["environment_report"] / "report.json"))
                if not report["baseline_ready"]:
                    self.save(status="blocked", message="Environment preflight failed before agent launch; inspect the frozen environment report")
                if state["status"] == "running" and state["phase"] == "plan_reviewer" and state.get("plan_candidate") and (retry or not state.get("plan_environment_report")):
                    self.preflight(dependencies(self.root / state["plan_candidate"]))
                while state["status"] == "running":
                    if (self.root / "STOP").exists():
                        self.save(status="paused", message="Stopped between turns")
                        break
                    role = state["phase"]
                    if previous_error:
                        self.event("explicit_retry", role=role, previous_error=previous_error)
                        previous_error = None
                    result = self.turn(role)
                    if result is None:
                        break
                    if result == "advanced":
                        continue
                    if role in {"verifier", "plan_reviewer"}:
                        self.verify(result, plan_review=role == "plan_reviewer")
                    else:
                        self.handoff(role, result)
            except AgentError as error:
                self.save(status="paused" if error.paused else "harness_error", message=str(error))
                self.event("agent_error", message=str(error))
            except KeyboardInterrupt:
                self.save(status="paused", message="Interrupted by operator")
            except (OSError, ValueError, KeyError, TypeError) as error:
                self.save(status="harness_error", message=str(error))
                self.event("controller_error", message=str(error))
            self.publish_result()
            return state["status"]

    def publish_result(self):
        state = self.state
        write_json(self.root / "result.json", {
            "status": state["status"], "message": state["message"], "round": state["round"],
            "benchmark": state["candidate"], "candidate_sha256": state["candidate_sha256"],
            "accepted": state["status"] == "accepted", "updated_at": now(),
            "plan_round": state["plan_round"], "approved_plan": state["approved_plan"],
            "plan_candidate_sha256": state["plan_candidate_sha256"], "plan_review": state["plan_review"],
            "environment_report": state.get("environment_report"),
            "plan_environment_report": state.get("plan_environment_report"),
        })
