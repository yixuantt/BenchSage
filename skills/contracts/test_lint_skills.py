#!/usr/bin/env python3
"""Comprehensive test suite for benchsage-skills static contract linter."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LINTER_PATH = HERE / "lint_skills.py"

spec = importlib.util.spec_from_file_location("lint_skills", LINTER_PATH)
lint_skills = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint_skills)
SkillLinter = lint_skills.SkillLinter


SAMPLE_VALID_DOMAIN = """---
name: benchsage-sample-domain
description: Construct agent benchmark tasks for sample domain evaluating genuine target capability with authentic environments.
---

# Sample Domain Benchmark Engineering

## 1. Scope & Contracts

### Input Context
- **Input Context**: Benchmark measurement request and candidate plan specifying quotas.

### Output Artifacts
- **Output Artifacts**: Validated task package conforming to contracts/task_package.md.

### Role Boundary
- **Role Boundary**: Designer defines domain task templates and contracts without authoring solver code.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Authentic domain problem solving capability in realistic multi-module settings.

### Observable Evidence
- **Observable Evidence**: Deterministic state mutations, protocol responses, and regression test outputs.

### Construct Smells
- **Construct Smells**: Synthetic in-memory mock lookups and trivial scalar scripts.

## 3. Operational Procedure

### Step 1: Source Selection
Select authentic domain repositories, realistic schemas, and reproducible data sources.

### Step 2: Environment Provisioning
Pin dependencies, base images, and runtime containers with immutable recipes.

### Step 3: Reference Solution Authoring
Develop gold reference solution operating strictly via the public participant interface.

### Step 4: Admission Gate Verification
Run static contract checks, build isolation, gold verification, and boundary tests.

## 4. Critical Invariants & Pitfalls

- Multi-module dependency trees must be preserved to evaluate target capability.
- Grader crash must return harness error rather than a synthetic zero.
- Protected files must remain isolated from agent visibility during execution.

## 5. Decision Heuristics & Trade-offs

| Architecture Paradigm | Structural Characteristics | Primary Trade-offs | Recommended Use |
|---|---|---|---|
| Mined Instances | Authentic production commits | High acquisition cost | Production evaluation |
| Synthetic Generators | Pinned generator grammars | Scalable volume | Diagnostic exploration |
| Hybrid Workflows | Mined seeds + transformations | High setup complexity | Complex protocol testing |

## 6. Self-Verification Checklist

- [ ] Static validation passes with zero errors via validate_task_package.py.
- [ ] Gold reference solution passes through public interface with reward 1.0.
- [ ] At least one boundary case declared in oracle.json scoring in [0, 1).
- [ ] Visibility isolation verified to prevent private answer leaks.
"""


class TestFrontmatterChecks(unittest.TestCase):
    def setUp(self):
        self.linter = SkillLinter()

    def test_valid_frontmatter_passes(self):
        issues = self.linter.lint_string(SAMPLE_VALID_DOMAIN, tier="domain")
        fm_issues = [i for i in issues if i.rule_id.startswith("FM")]
        self.assertEqual(fm_issues, [])

    def test_missing_frontmatter_fails(self):
        # Omit frontmatter completely
        text = "# Title\n\nSome content without frontmatter."
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("FM001", rule_ids)

    def test_missing_closing_delimiter_fails(self):
        text = "---\nname: test\ndescription: A valid long description here.\n# Title"
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("FM001", rule_ids)

    def test_malformed_yaml_fails(self):
        text = "---\nname: [unclosed list\ndescription: valid\n---\n# Title"
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("FM002", rule_ids)

    def test_missing_name_fails(self):
        text = SAMPLE_VALID_DOMAIN.replace("name: benchsage-sample-domain\n", "")
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("FM003", rule_ids)

    def test_empty_description_fails(self):
        text = SAMPLE_VALID_DOMAIN.replace(
            "description: Construct agent benchmark tasks for sample domain evaluating genuine target capability with authentic environments.",
            'description: ""',
        )
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("FM004", rule_ids)

    def test_short_description_fails(self):
        text = SAMPLE_VALID_DOMAIN.replace(
            "description: Construct agent benchmark tasks for sample domain evaluating genuine target capability with authentic environments.",
            'description: "Too short"',
        )
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("FM004", rule_ids)


class TestStructureChecks(unittest.TestCase):
    def setUp(self):
        self.linter = SkillLinter()

    def test_valid_6_part_domain_anatomy_passes(self):
        issues = self.linter.lint_string(SAMPLE_VALID_DOMAIN, tier="domain")
        str_issues = [i for i in issues if i.rule_id.startswith("STR")]
        self.assertEqual(str_issues, [])

    def test_missing_section_fails(self):
        # Test missing each of Section 1 through Section 6
        for sec_num, sec_name in lint_skills.CANONICAL_SECTION_NAMES.items():
            pattern = lint_skills.SECTION_PATTERNS[sec_num]
            lines = [l for l in SAMPLE_VALID_DOMAIN.splitlines() if not pattern.search(l)]
            modified_text = "\n".join(lines)
            issues = self.linter.lint_string(modified_text, tier="domain")
            rule_ids = [i.rule_id for i in issues]
            expected_rule = f"STR00{sec_num}"
            self.assertIn(expected_rule, rule_ids, f"Expected {expected_rule} when missing {sec_name}")

    def test_out_of_order_sections_fails(self):
        # Swap Section 2 and Section 3
        text = SAMPLE_VALID_DOMAIN.replace(
            "## 2. Construct Validity Criteria", "## TEMP_PLACEHOLDER"
        ).replace(
            "## 3. Operational Procedure", "## 2. Construct Validity Criteria"
        ).replace(
            "## TEMP_PLACEHOLDER", "## 3. Operational Procedure"
        )
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("STR010", rule_ids)

    def test_spine_skills_valid_structure_passes(self):
        # Test real spine skills in the repository
        spine_files = [
            ROOT / "planner" / "SKILL.md",
            ROOT / "plan-reviewer" / "SKILL.md",
            ROOT / "builder" / "SKILL.md",
            ROOT / "verifier" / "SKILL.md",
        ]
        for spine_file in spine_files:
            self.assertTrue(spine_file.exists(), f"Spine file missing: {spine_file}")
            issues = self.linter.lint_file(spine_file, tier="spine")
            self.assertEqual(issues, [], f"Unexpected issues in {spine_file}: {issues}")

    def test_spine_missing_procedure_fails(self):
        planner_content = (ROOT / "planner" / "SKILL.md").read_text()
        # Remove Section 3 Operational Procedure
        lines = [l for l in planner_content.splitlines() if not lint_skills.SECTION_PATTERNS[3].search(l)]
        modified = "\n".join(lines)
        issues = self.linter.lint_string(modified, tier="spine")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("STR020", rule_ids)

    def test_root_skill_passes(self):
        root_skill = ROOT / "SKILL.md"
        self.assertTrue(root_skill.exists())
        issues = self.linter.lint_file(root_skill, tier="root")
        self.assertEqual(issues, [])


class TestIOContractChecks(unittest.TestCase):
    def setUp(self):
        self.linter = SkillLinter()

    def test_valid_io_contracts_passes(self):
        issues = self.linter.lint_string(SAMPLE_VALID_DOMAIN, tier="domain")
        ioc_issues = [i for i in issues if i.rule_id.startswith("IOC")]
        self.assertEqual(ioc_issues, [])

    def test_missing_input_context_fails(self):
        text = SAMPLE_VALID_DOMAIN.replace("### Input Context\n- **Input Context**: Benchmark measurement request and candidate plan specifying quotas.\n", "")
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("IOC001", rule_ids)

    def test_missing_output_artifacts_fails(self):
        text = SAMPLE_VALID_DOMAIN.replace("### Output Artifacts\n- **Output Artifacts**: Validated task package conforming to contracts/task_package.md.\n", "")
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("IOC002", rule_ids)

    def test_missing_role_boundary_fails(self):
        text = SAMPLE_VALID_DOMAIN.replace("### Role Boundary\n- **Role Boundary**: Designer defines domain task templates and contracts without authoring solver code.\n", "")
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("IOC003", rule_ids)

    def test_placeholder_in_input_rejected(self):
        text = SAMPLE_VALID_DOMAIN.replace(
            "Benchmark measurement request and candidate plan",
            "Benchmark measurement request [TODO] and candidate plan TBD",
        )
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("IOC005", rule_ids)

    def test_placeholder_in_output_rejected(self):
        text = SAMPLE_VALID_DOMAIN.replace(
            "Validated task package conforming to contracts/task_package.md",
            "Validated task package [TBD]",
        )
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("IOC005", rule_ids)

    def test_spine_missing_preamble_contract_fails(self):
        planner_content = (ROOT / "planner" / "SKILL.md").read_text()
        # Remove line with Input: and Output:
        lines = [l for l in planner_content.splitlines() if not (l.startswith("Input:") and "Output:" in l)]
        modified = "\n".join(lines)
        issues = self.linter.lint_string(modified, tier="spine")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("IOC004", rule_ids)


class TestRoleSemantics(unittest.TestCase):
    def setUp(self):
        self.linter = SkillLinter()
        verifier_path = (
            ROOT / "domains" / "multimodal" / "verifier" / "SKILL.md"
        )
        self.assertTrue(verifier_path.is_file())
        self.base = verifier_path.read_text()
        self.path = verifier_path

    def test_verifier_builder_heading_rejected(self):
        text = self.base.replace(
            "### Step 2:", "### Step 2: Observation & Interface Surface Mapping:", 1
        )
        issues = self.linter.lint_string(text, file_path=self.path)
        self.assertTrue(any(i.rule_id == "ROLE001" for i in issues))

    def test_builder_file_not_flagged_by_role001(self):
        builder_path = (
            ROOT / "domains" / "multimodal" / "builder" / "SKILL.md"
        )
        issues = self.linter.lint_string(builder_path.read_text(), file_path=builder_path)
        self.assertFalse(any(i.rule_id == "ROLE001" for i in issues))

    def test_filler_path_stability_invariant_rejected(self):
        text = self.base.replace(
            "## 4.", "- *Invariant 9 (Sub-skill Path Stability)*: keep links stable.\n\n## 4.", 1
        )
        issues = self.linter.lint_string(text, file_path=self.path)
        self.assertTrue(any(i.rule_id == "ROLE002" for i in issues))

    def test_clean_verifier_passes_role_rules(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "domains" / "demo" / "verifier" / "sub-skills" / "demo" / "SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text(SAMPLE_VALID_DOMAIN)
            issues = self.linter.lint_string(SAMPLE_VALID_DOMAIN, file_path=path)
        self.assertFalse(any(i.rule_id in ("ROLE001", "ROLE002") for i in issues))


class TestBannedSlogans(unittest.TestCase):
    def setUp(self):
        self.linter = SkillLinter()

    def test_clean_text_passes(self):
        issues = self.linter.lint_string(SAMPLE_VALID_DOMAIN, tier="domain")
        slo_issues = [i for i in issues if i.rule_id == "SLO001"]
        self.assertEqual(slo_issues, [])

    def test_anti_toy_gate_detected(self):
        text = SAMPLE_VALID_DOMAIN + "\nEnsure you pass the Anti-Toy Gate before release.\n"
        issues = self.linter.lint_string(text, tier="domain")
        slo_issues = [i for i in issues if i.rule_id == "SLO001"]
        self.assertTrue(len(slo_issues) > 0)
        self.assertIn("Construct Validity & Observability Gate", slo_issues[0].suggestion)

    def test_avoid_20_row_detected(self):
        text = SAMPLE_VALID_DOMAIN + "\nRemember to avoid 20-row toys in benchmark construction.\n"
        issues = self.linter.lint_string(text, tier="domain")
        slo_issues = [i for i in issues if i.rule_id == "SLO001"]
        self.assertTrue(len(slo_issues) > 0)
        self.assertIn("Structural Invariants", slo_issues[0].suggestion)

    def test_toy_calculator_detected(self):
        text = SAMPLE_VALID_DOMAIN + "\nDo not build a toy calculator mock.\n"
        issues = self.linter.lint_string(text, tier="domain")
        slo_issues = [i for i in issues if i.rule_id == "SLO001"]
        self.assertTrue(len(slo_issues) > 0)

    def test_case_insensitive_matching(self):
        for phrase in ["anti-toy", "ANTI-TOY", "Anti-Toy", "anti_toy"]:
            text = SAMPLE_VALID_DOMAIN + f"\nCheck {phrase} rule.\n"
            issues = self.linter.lint_string(text, tier="domain")
            slo_issues = [i for i in issues if i.rule_id == "SLO001"]
            self.assertTrue(len(slo_issues) > 0, f"Failed to detect {phrase}")

    def test_line_number_reported_accurately(self):
        lines = SAMPLE_VALID_DOMAIN.splitlines()
        target_idx = 25
        lines.insert(target_idx, "Prohibited phrase: Anti-Toy Gate here.")
        text = "\n".join(lines)
        issues = self.linter.lint_string(text, tier="domain")
        slo_issues = [i for i in issues if i.rule_id == "SLO001"]
        self.assertTrue(len(slo_issues) > 0)
        self.assertEqual(slo_issues[0].line_number, target_idx + 1)


class TestLinkValidation(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.library_root = self.tmp / "library"
        self.library_root.mkdir()
        (self.library_root / "contracts").mkdir()
        self.skill_file = self.library_root / "test-skill.md"
        self.linter = SkillLinter(library_root=self.library_root)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp)

    def test_valid_relative_link_passes(self):
        target_file = self.library_root / "target.md"
        target_file.write_text("# Target file")
        content = SAMPLE_VALID_DOMAIN + f"\nRefer to [target](target.md).\n"
        self.skill_file.write_text(content)
        issues = self.linter.lint_file(self.skill_file, tier="domain")
        lnk_issues = [i for i in issues if i.rule_id.startswith("LNK")]
        self.assertEqual(lnk_issues, [])

    def test_broken_relative_link_fails(self):
        content = SAMPLE_VALID_DOMAIN + "\nRefer to [broken](missing_target.md).\n"
        self.skill_file.write_text(content)
        issues = self.linter.lint_file(self.skill_file, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("LNK001", rule_ids)

    def test_external_url_ignored(self):
        content = SAMPLE_VALID_DOMAIN + "\nRefer to [paper](https://arxiv.org/abs/2412.01778).\n"
        self.skill_file.write_text(content)
        issues = self.linter.lint_file(self.skill_file, tier="domain")
        lnk_issues = [i for i in issues if i.rule_id.startswith("LNK")]
        self.assertEqual(lnk_issues, [])

    def test_anchor_links_handled(self):
        target_file = self.library_root / "target.md"
        target_file.write_text("# Target file\n## Section 1")
        content = SAMPLE_VALID_DOMAIN + "\nRefer to [section](target.md#section-1) and [internal](#self-verification-checklist).\n"
        self.skill_file.write_text(content)
        issues = self.linter.lint_file(self.skill_file, tier="domain")
        lnk_issues = [i for i in issues if i.rule_id.startswith("LNK")]
        self.assertEqual(lnk_issues, [])

    def test_path_traversal_escape_rejected(self):
        content = SAMPLE_VALID_DOMAIN + "\nRefer to [escape](../../outside.md).\n"
        self.skill_file.write_text(content)
        issues = self.linter.lint_file(self.skill_file, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("LNK002", rule_ids)


class TestContentQuality(unittest.TestCase):
    def setUp(self):
        self.linter = SkillLinter()

    def test_trade_off_table_present_passes(self):
        issues = self.linter.lint_string(SAMPLE_VALID_DOMAIN, tier="domain")
        qua_issues = [i for i in issues if i.rule_id == "QUA001"]
        self.assertEqual(qua_issues, [])

    def test_trade_off_table_missing_fails(self):
        # Remove the table lines from Section 5
        lines = [l for l in SAMPLE_VALID_DOMAIN.splitlines() if not l.startswith("|")]
        text = "\n".join(lines)
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("QUA001", rule_ids)

    def test_self_verification_checklist_passes(self):
        issues = self.linter.lint_string(SAMPLE_VALID_DOMAIN, tier="domain")
        qua_issues = [i for i in issues if i.rule_id == "QUA002"]
        self.assertEqual(qua_issues, [])

    def test_self_verification_checklist_missing_fails(self):
        # Remove checklist items from Section 6
        lines = [l for l in SAMPLE_VALID_DOMAIN.splitlines() if not l.strip().startswith("- [ ]")]
        text = "\n".join(lines)
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("QUA002", rule_ids)

    def test_self_verification_checklist_insufficient_fails(self):
        # Keep only 2 checklist items (requires >= 3)
        lines = SAMPLE_VALID_DOMAIN.splitlines()
        found = 0
        filtered = []
        for l in lines:
            if l.strip().startswith("- [ ]"):
                found += 1
                if found > 2:
                    continue
            filtered.append(l)
        text = "\n".join(filtered)
        issues = self.linter.lint_string(text, tier="domain")
        rule_ids = [i.rule_id for i in issues]
        self.assertIn("QUA002", rule_ids)


class TestCLIOperation(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.clean_file = self.tmp / "clean.md"
        self.clean_file.write_text(SAMPLE_VALID_DOMAIN)

        self.failing_file = self.tmp / "failing.md"
        failing_content = SAMPLE_VALID_DOMAIN + "\nProhibited Anti-Toy Gate slogan here.\n"
        self.failing_file.write_text(failing_content)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp)

    def test_cli_exit_0_on_passing_target(self):
        cmd = [sys.executable, str(LINTER_PATH), str(self.clean_file)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, f"Expected 0 but got {res.returncode}. Output: {res.stdout} {res.stderr}")

    def test_cli_exit_1_on_failing_target(self):
        cmd = [sys.executable, str(LINTER_PATH), str(self.failing_file)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 1, f"Expected 1 but got {res.returncode}. Output: {res.stdout}")

    def test_cli_exit_2_on_invalid_path(self):
        cmd = [sys.executable, str(LINTER_PATH), str(self.tmp / "nonexistent.md")]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 2, f"Expected 2 but got {res.returncode}")

    def test_cli_json_output_format(self):
        cmd = [sys.executable, str(LINTER_PATH), str(self.failing_file), "--format", "json"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)
        data = json.loads(res.stdout)
        self.assertEqual(data["total_files"], 1)
        self.assertEqual(data["failed_files"], 1)
        self.assertGreaterEqual(data["total_issues"], 1)
        self.assertTrue(any(i["rule"] == "SLO001" for i in data["issues"]))

    def test_cli_rule_filter(self):
        # Filtering for a rule not in failing_file (e.g., FM001) should yield 0 issues and exit 0
        cmd = [sys.executable, str(LINTER_PATH), str(self.failing_file), "--rule", "FM001"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)

        # Filtering for SLO001 should yield exit 1
        cmd = [sys.executable, str(LINTER_PATH), str(self.failing_file), "--rule", "SLO001"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)


if __name__ == "__main__":
    unittest.main()
