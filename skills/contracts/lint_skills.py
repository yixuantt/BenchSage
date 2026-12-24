#!/usr/bin/env python3
"""Automated static contract linter for benchsage-skills.

Enforces:
1. Standardized 6-part anatomy on domain skills and standardized spine anatomy on spine skills.
2. Explicit, substantive Input/Output contracts with zero vacuous placeholders.
3. Prohibited terms blacklist (purging deprecated Anti-Toy slogans).
4. Relative link and asset path resolution within repository boundaries.
5. Markdown tables in Trade-offs (Sec 5) and checklist items in Self-Verification (Sec 6).
"""
import argparse
from dataclasses import dataclass
from enum import Enum
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Set, Tuple
import yaml


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"


@dataclass
class Issue:
    file_path: Path
    line_number: int
    rule_id: str
    message: str
    severity: Severity = Severity.ERROR
    suggestion: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "file": str(self.file_path),
            "line": self.line_number,
            "rule": self.rule_id,
            "severity": self.severity.value,
            "message": self.message,
            "suggestion": self.suggestion,
        }


RULES: Dict[str, str] = {
    "FM001": "Missing YAML frontmatter delimiters ('---')",
    "FM002": "YAML syntax error in frontmatter",
    "FM003": "Missing or empty 'name' property in frontmatter",
    "FM004": "Missing or non-substantive 'description' in frontmatter (< 20 characters)",
    "TIT001": "Missing or multiple top-level '# ' title headings (must have exactly one)",
    "STR001": "Missing Section 1: Scope & Contracts",
    "STR002": "Missing Section 2: Construct Validity Criteria",
    "STR003": "Missing Section 3: Operational Procedure",
    "STR004": "Missing Section 4: Critical Invariants & Pitfalls",
    "STR005": "Missing Section 5: Decision Heuristics & Trade-offs",
    "STR006": "Missing Section 6: Self-Verification Checklist",
    "STR010": "Out-of-order section anatomy (sections must follow canonical 1..6 sequence)",
    "STR020": "Missing required Spine functional sections",
    "IOC001": "Missing 'Input Context' declaration in Section 1",
    "IOC002": "Missing 'Output Artifacts' declaration in Section 1",
    "IOC003": "Missing 'Role Boundary' declaration in Section 1",
    "IOC004": "Missing Preamble Input/Output contract",
    "IOC005": "Vacuous placeholder detected ('TODO', 'TBD', etc.)",
    "SLO001": "Deprecated Anti-Toy slogan or negative phrasing detected",
    "LNK001": "Broken relative markdown link",
    "LNK002": "Markdown link escapes repository root",
    "QUA001": "Section 5 lacks Trade-off comparison table",
    "QUA002": "Section 6 lacks verification checklist items (>= 3 items required)",
    "ROLE001": "Verifier skill uses builder-flavored step headings (interface mapping / oracle construction)",
    "ROLE002": "Filler invariant 'Sub-skill Path Stability' (link hygiene is not a benchmark pitfall)",
}

CANONICAL_SECTION_NAMES: Dict[int, str] = {
    1: "Scope & Contracts",
    2: "Construct Validity Criteria",
    3: "Operational Procedure",
    4: "Critical Invariants & Pitfalls",
    5: "Decision Heuristics & Trade-offs",
    6: "Self-Verification Checklist",
}

SECTION_PATTERNS: Dict[int, re.Pattern] = {
    1: re.compile(
        r'^\s*##\s*(?:1[\.\s\:\-])?.*?(?:Scope\s*&\s*Contracts|Scope\s+and\s+Contracts)',
        re.IGNORECASE,
    ),
    2: re.compile(
        r'^\s*##\s*(?:2[\.\s\:\-])?.*?(?:Construct\s+Validity\s+Criteria|Construct\s+Validity)',
        re.IGNORECASE,
    ),
    3: re.compile(
        r'^\s*##\s*(?:3[\.\s\:\-])?.*?(?:Operational\s+Procedure)',
        re.IGNORECASE,
    ),
    4: re.compile(
        r'^\s*##\s*(?:4[\.\s\:\-])?.*?(?:Critical\s+Invariants\s*&\s*Pitfalls|Critical\s+Invariants\s+and\s+Pitfalls|Critical\s+Invariants)',
        re.IGNORECASE,
    ),
    5: re.compile(
        r'^\s*##\s*(?:5[\.\s\:\-])?.*?(?:Decision\s+Heuristics\s*&\s*Trade-offs|Decision\s+Heuristics\s+and\s+Trade-offs|Decision\s+Heuristics)',
        re.IGNORECASE,
    ),
    6: re.compile(
        r'^\s*##\s*(?:6[\.\s\:\-])?.*?(?:Self-Verification\s+Checklist|Self-Verification)',
        re.IGNORECASE,
    ),
}

BANNED_SLOGAN_PATTERNS: List[Tuple[re.Pattern, str]] = [
    (
        re.compile(r'\banti[-_ ]?toy\s+gate\b', re.IGNORECASE),
        "Construct Validity & Observability Gate",
    ),
    (
        re.compile(r'\bavoid\s+20[- ]row\s+toys?\b', re.IGNORECASE),
        "Structural Invariants (multi-module, realistic dependencies, state deltas)",
    ),
    (
        re.compile(r'\banti[-_ ]?toy\s+design\s+rules?\b', re.IGNORECASE),
        "Construct Validity Criteria",
    ),
    (
        re.compile(r'\banti[-_ ]?toy\s+construction\b', re.IGNORECASE),
        "Construct Validity & Observability Verification",
    ),
    (
        re.compile(r'\bauthored\s+toy\b', re.IGNORECASE),
        "Reference Implementation / Architectural Archetype",
    ),
    (
        re.compile(
            r'\btoy\s+(mock|mocks|calculator|calculators|table|tables|math|json|jsons)\b',
            re.IGNORECASE,
        ),
        "synthetic in-memory mock / ungrounded toy artifact",
    ),
    (
        re.compile(r'\bfake\s+in[- ]memory\b', re.IGNORECASE),
        "synthetic in-memory mock",
    ),
    (
        re.compile(r'\bsynthetic\s+toys?\b', re.IGNORECASE),
        "synthetic mock / ungrounded benchmark item",
    ),
    (
        re.compile(r'\banti[-_ ]?toy\b', re.IGNORECASE),
        "Construct Validity / Construct Complexity",
    ),
]

PLACEHOLDER_PATTERN: re.Pattern = re.compile(
    r'\b(TODO|FIXME|TBD|PLACEHOLDER)\b|\[(TODO|TBD|placeholder|\.\.\.)\]',
    re.IGNORECASE,
)

MD_LINK_PATTERN: re.Pattern = re.compile(r'\[([^\]]*)\]\(([^)]+)\)')
TABLE_DELIM_PATTERN: re.Pattern = re.compile(r'\|\s*:?-+:?\s*\|')
CHECKLIST_PATTERN: re.Pattern = re.compile(r'^\s*(?:(?:[-*]|\d+\.)\s*)?\[[ xX]\]')


@dataclass
class SectionInfo:
    heading: str
    line_num: int
    canonical_num: Optional[int]
    lines: List[Tuple[int, str]]


def determine_skill_tier(file_path: Path, library_root: Optional[Path] = None) -> str:
    """Determine skill tier: 'root', 'spine', or 'domain'."""
    resolved_file = file_path.resolve()
    if library_root:
        resolved_root = library_root.resolve()
        try:
            rel = resolved_file.relative_to(resolved_root)
            if rel == Path("SKILL.md") and (resolved_root / "contracts").exists():
                return "root"
            if len(rel.parts) >= 2 and rel.parts[0] in {"planner", "plan-reviewer", "builder", "verifier"}:
                return "spine"
            if len(rel.parts) >= 2 and rel.parts[0] == "domains":
                return "domain"
        except ValueError:
            pass

    parts = resolved_file.parts
    if "domains" in parts:
        return "domain"
    if any(p in {"planner", "plan-reviewer", "builder", "verifier"} for p in parts):
        return "spine"
    if resolved_file.name == "SKILL.md" and library_root and (library_root.resolve() / "contracts").exists():
        if resolved_file == (library_root.resolve() / "SKILL.md"):
            return "root"
    return "domain"


class SkillLinter:
    """Linter engine for benchsage skill markdown documents."""

    def __init__(self, library_root: Optional[Path] = None):
        self.library_root = library_root.resolve() if library_root else None

    def lint_file(self, file_path: Path, tier: Optional[str] = None) -> List[Issue]:
        """Lint a single skill markdown file."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception as e:
            return [
                Issue(
                    file_path=file_path,
                    line_number=1,
                    rule_id="FM001",
                    message=f"Failed to read file: {e}",
                    severity=Severity.ERROR,
                )
            ]
        return self.lint_string(content, file_path=file_path, tier=tier)

    def lint_string(
        self,
        content: str,
        file_path: Optional[Path] = None,
        tier: Optional[str] = None,
    ) -> List[Issue]:
        """Lint skill markdown content from a string."""
        target_path = file_path or Path("SKILL.md")
        actual_tier = tier or determine_skill_tier(target_path, self.library_root)
        issues: List[Issue] = []

        all_lines = content.splitlines()

        # 1. Frontmatter validation (FM001-FM004)
        fm_data, body_start_line, body_lines = self._parse_frontmatter(
            target_path, all_lines, issues
        )

        # 2. Top-level Title validation (TIT001)
        h1_line_no = self._check_title(target_path, body_lines, body_start_line, issues)

        # 3. Section breakdown
        preamble_lines, sections = self._extract_sections(body_lines, h1_line_no)

        # 4. Section structure & contract validation
        if actual_tier == "domain":
            self._check_domain_sections(target_path, sections, h1_line_no, issues)
        elif actual_tier == "spine":
            self._check_spine_sections(
                target_path, sections, preamble_lines, h1_line_no, issues
            )
        elif actual_tier == "root":
            self._check_root_sections(target_path, sections, h1_line_no, issues)

        # 5. Vacuous placeholder checks across all lines (IOC005)
        self._check_placeholders(target_path, all_lines, issues)

        # 6. Deprecated slogan checks across all lines (SLO001)
        self._check_slogans(target_path, all_lines, issues)

        # 7. Relative markdown link checks (LNK001, LNK002)
        self._check_links(target_path, body_lines, issues)

        # 8. Role-semantics checks (ROLE001, ROLE002)
        self._check_role_semantics(target_path, all_lines, actual_tier, issues)

        # Sort issues by line number then rule_id
        issues.sort(key=lambda x: (x.line_number, x.rule_id))
        return issues

    def _check_role_semantics(
        self,
        file_path: Path,
        all_lines: List[str],
        tier: str,
        issues: List[Issue],
    ) -> None:
        if tier != "domain":
            return
        is_verifier = re.search(r"(?:^|/)verifier(?:/|$)", str(file_path)) is not None
        for line_no, line in enumerate(all_lines, start=1):
            if is_verifier and re.match(r'^\s*#{2,4}\s*Step\s+\d+:.*(?:Interface Surface Mapping|Oracle & Boundary Controls Construction)', line):
                issues.append(
                    Issue(
                        file_path=file_path,
                        line_number=line_no,
                        rule_id="ROLE001",
                        message="Verifier skill uses a builder-flavored step heading (verifiers audit, they do not map interfaces or construct oracles)",
                        suggestion="Use audit-flavored headings, e.g. 'Step 2: Declared Interface & Package Surface Audit' / 'Step 3: Oracle & Boundary Controls Audit'",
                    )
                )
            if re.match(r'^\s*-\s*\*Invariant \d+ \(Sub-skill Path Stability\)', line):
                issues.append(
                    Issue(
                        file_path=file_path,
                        line_number=line_no,
                        rule_id="ROLE002",
                        message="Filler invariant: 'Sub-skill Path Stability' is link hygiene, not a benchmark pitfall",
                        suggestion="Delete this invariant and renumber the remaining ones",
                    )
                )

    def _parse_frontmatter(
        self,
        file_path: Path,
        all_lines: List[str],
        issues: List[Issue],
    ) -> Tuple[Optional[Dict[str, Any]], int, List[Tuple[int, str]]]:
        if not all_lines:
            issues.append(
                Issue(
                    file_path=file_path,
                    line_number=1,
                    rule_id="FM001",
                    message="Skill file is empty; missing YAML frontmatter delimiters ('---')",
                    suggestion="Add YAML frontmatter bounded by '---'",
                )
            )
            return None, 1, []

        if not all_lines[0].strip().startswith("---"):
            issues.append(
                Issue(
                    file_path=file_path,
                    line_number=1,
                    rule_id="FM001",
                    message="Missing leading YAML frontmatter delimiter ('---')",
                    suggestion="Skill files must begin with '---' on line 1",
                )
            )
            return None, 1, [(idx, line) for idx, line in enumerate(all_lines, 1)]

        closing_idx = -1
        for idx in range(1, len(all_lines)):
            if all_lines[idx].strip() == "---":
                closing_idx = idx
                break

        if closing_idx == -1:
            issues.append(
                Issue(
                    file_path=file_path,
                    line_number=len(all_lines),
                    rule_id="FM001",
                    message="Missing closing YAML frontmatter delimiter ('---')",
                    suggestion="Add closing '---' delimiter after frontmatter",
                )
            )
            return None, 1, [(idx, line) for idx, line in enumerate(all_lines, 1)]

        fm_text = "\n".join(all_lines[1:closing_idx])
        body_lines = [
            (idx + 1, all_lines[idx]) for idx in range(closing_idx + 1, len(all_lines))
        ]
        body_start_line = closing_idx + 2

        try:
            data = yaml.safe_load(fm_text)
        except yaml.YAMLError as exc:
            err_line = 1
            if hasattr(exc, "problem_mark") and exc.problem_mark:
                err_line = exc.problem_mark.line + 2
            issues.append(
                Issue(
                    file_path=file_path,
                    line_number=err_line,
                    rule_id="FM002",
                    message=f"YAML parsing syntax error in frontmatter: {exc}",
                    suggestion="Fix YAML syntax in frontmatter",
                )
            )
            return None, body_start_line, body_lines

        if data is None:
            data = {}
        if not isinstance(data, dict):
            issues.append(
                Issue(
                    file_path=file_path,
                    line_number=1,
                    rule_id="FM002",
                    message="Frontmatter must be a YAML mapping (key-value pairs)",
                    suggestion="Ensure frontmatter contains valid dictionary fields",
                )
            )
            return None, body_start_line, body_lines

        # Check name (FM003)
        name = data.get("name")
        if name is None or not str(name).strip():
            issues.append(
                Issue(
                    file_path=file_path,
                    line_number=1,
                    rule_id="FM003",
                    message="Missing or empty 'name' property in frontmatter",
                    suggestion="Provide non-empty string 'name' in frontmatter",
                )
            )

        # Check description (FM004)
        desc = data.get("description")
        if desc is None or not str(desc).strip():
            issues.append(
                Issue(
                    file_path=file_path,
                    line_number=1,
                    rule_id="FM004",
                    message="Missing or empty 'description' property in frontmatter",
                    suggestion="Provide substantive description (>= 20 chars)",
                )
            )
        elif len(str(desc).strip()) < 20:
            issues.append(
                Issue(
                    file_path=file_path,
                    line_number=1,
                    rule_id="FM004",
                    message=f"Frontmatter description is too short ({len(str(desc).strip())} chars; minimum 20 chars)",
                    suggestion="Provide substantive description (>= 20 chars)",
                )
            )

        return data, body_start_line, body_lines

    def _check_title(
        self,
        file_path: Path,
        body_lines: List[Tuple[int, str]],
        body_start_line: int,
        issues: List[Issue],
    ) -> int:
        h1_lines: List[Tuple[int, str]] = []
        in_code = False
        fence = ""

        for line_no, line in body_lines:
            stripped = line.strip()
            if not in_code:
                if stripped.startswith("```") or stripped.startswith("~~~"):
                    in_code = True
                    fence = stripped[:3]
                    continue
            else:
                if stripped.startswith(fence):
                    in_code = False
                    fence = ""
                continue

            if stripped.startswith("# ") and not stripped.startswith("## "):
                h1_lines.append((line_no, line))

        if len(h1_lines) == 0:
            issues.append(
                Issue(
                    file_path=file_path,
                    line_number=body_start_line,
                    rule_id="TIT001",
                    message="Missing top-level '# <Title>' heading",
                    suggestion="Ensure exactly one top-level '# <Title>' exists",
                )
            )
            return body_start_line
        elif len(h1_lines) > 1:
            for line_no, _ in h1_lines[1:]:
                issues.append(
                    Issue(
                        file_path=file_path,
                        line_number=line_no,
                        rule_id="TIT001",
                        message=f"Duplicate top-level '# <Title>' heading found (total {len(h1_lines)})",
                        suggestion="Ensure exactly one top-level '# <Title>' exists",
                    )
                )
            return h1_lines[0][0]
        return h1_lines[0][0]

    def _extract_sections(
        self,
        body_lines: List[Tuple[int, str]],
        h1_line_no: int,
    ) -> Tuple[List[Tuple[int, str]], List[SectionInfo]]:
        preamble_lines: List[Tuple[int, str]] = []
        sections: List[SectionInfo] = []
        current_section: Optional[SectionInfo] = None
        past_h1 = False

        in_code = False
        fence = ""

        for line_no, line in body_lines:
            stripped = line.strip()
            if not in_code:
                if stripped.startswith("```") or stripped.startswith("~~~"):
                    in_code = True
                    fence = stripped[:3]
                    if current_section:
                        current_section.lines.append((line_no, line))
                    elif past_h1:
                        preamble_lines.append((line_no, line))
                    continue
            else:
                if stripped.startswith(fence):
                    in_code = False
                    fence = ""
                if current_section:
                    current_section.lines.append((line_no, line))
                elif past_h1:
                    preamble_lines.append((line_no, line))
                continue

            if stripped.startswith("# ") and not stripped.startswith("## "):
                past_h1 = True
                continue

            if stripped.startswith("## ") and not stripped.startswith("### "):
                heading_text = stripped[3:].strip()
                canonical_num: Optional[int] = None
                for sec_num, pat in SECTION_PATTERNS.items():
                    if pat.search(line):
                        canonical_num = sec_num
                        break

                current_section = SectionInfo(
                    heading=heading_text,
                    line_num=line_no,
                    canonical_num=canonical_num,
                    lines=[],
                )
                sections.append(current_section)
                continue

            if current_section:
                current_section.lines.append((line_no, line))
            elif past_h1:
                preamble_lines.append((line_no, line))

        return preamble_lines, sections

    def _check_domain_sections(
        self,
        file_path: Path,
        sections: List[SectionInfo],
        h1_line_no: int,
        issues: List[Issue],
    ) -> None:
        present_nums = {s.canonical_num for s in sections if s.canonical_num is not None}

        # Check missing sections 1..6 (STR001-STR006)
        for sec_idx in range(1, 7):
            if sec_idx not in present_nums:
                rule_id = f"STR00{sec_idx}"
                sec_name = CANONICAL_SECTION_NAMES[sec_idx]
                issues.append(
                    Issue(
                        file_path=file_path,
                        line_number=h1_line_no,
                        rule_id=rule_id,
                        message=f"Missing Section {sec_idx}: '{sec_name}'",
                        suggestion=f"Add '## {sec_idx}. {sec_name}'",
                    )
                )

        # Check section order (STR010)
        observed_nums = [
            s.canonical_num for s in sections if s.canonical_num is not None
        ]
        if observed_nums != sorted(observed_nums):
            for i in range(len(observed_nums) - 1):
                if observed_nums[i] > observed_nums[i + 1]:
                    out_sec = next(
                        s for s in sections if s.canonical_num == observed_nums[i + 1]
                    )
                    issues.append(
                        Issue(
                            file_path=file_path,
                            line_number=out_sec.line_num,
                            rule_id="STR010",
                            message=f"Out-of-order section anatomy: Section {observed_nums[i + 1]} appears after Section {observed_nums[i]}",
                            suggestion="Reorder sections into canonical sequence 1 through 6",
                        )
                    )
                    break

        # Shared Section 1/5/6 contract checks (IOC001-IOC003, QUA001, QUA002)
        self._check_common_section_contracts(file_path, sections, issues)

    def _check_common_section_contracts(
        self, file_path: Path, sections: List[SectionInfo], issues: List[Issue]
    ) -> None:
        # Section 1 I/O contracts (IOC001-IOC003)
        sec1 = next((s for s in sections if s.canonical_num == 1), None)
        if sec1:
            sec1_text = "\n".join(l for _, l in sec1.lines)
            for pattern, rule_id, label, hint in (
                (r'\bInput\s+Context\b', "IOC001", "Input Context", "- **Input Context**: <format & schema>"),
                (r'\bOutput\s+Artifacts\b', "IOC002", "Output Artifacts", "- **Output Artifacts**: <artifact paths & specs>"),
                (r'\bRole\s+Boundary\b', "IOC003", "Role Boundary", "- **Role Boundary**: <must-dos and cross-role prohibitions>"),
            ):
                if not re.search(pattern, sec1_text, re.IGNORECASE):
                    issues.append(
                        Issue(
                            file_path=file_path,
                            line_number=sec1.line_num,
                            rule_id=rule_id,
                            message=f"Missing '{label}' declaration in Section 1",
                            suggestion=f"Add '{hint}' in Section 1",
                        )
                    )

        # Section 5 trade-off table (QUA001)
        sec5 = next((s for s in sections if s.canonical_num == 5), None)
        if sec5:
            has_table = any(TABLE_DELIM_PATTERN.search(l) for _, l in sec5.lines)
            if not has_table:
                issues.append(
                    Issue(
                        file_path=file_path,
                        line_number=sec5.line_num,
                        rule_id="QUA001",
                        message="Section 5 lacks Trade-off comparison table",
                        suggestion="Include markdown table ('|...|') comparing architectural paradigms in Section 5",
                    )
                )

        # Section 6 checklist (QUA002)
        sec6 = next((s for s in sections if s.canonical_num == 6), None)
        if sec6:
            checklist_count = sum(
                1 for _, l in sec6.lines if CHECKLIST_PATTERN.search(l)
            )
            if checklist_count < 3:
                issues.append(
                    Issue(
                        file_path=file_path,
                        line_number=sec6.line_num,
                        rule_id="QUA002",
                        message=f"Section 6 lacks sufficient verification checklist items (found {checklist_count}, required >= 3)",
                        suggestion="Include >= 3 checklist items ('- [ ]') in Section 6",
                    )
                )

    def _check_spine_sections(
        self,
        file_path: Path,
        sections: List[SectionInfo],
        preamble_lines: List[Tuple[int, str]],
        h1_line_no: int,
        issues: List[Issue],
    ) -> None:
        # Preamble contract check (IOC004)
        preamble_text = "\n".join(l for _, l in preamble_lines)
        has_input = bool(re.search(r'\bInput\s*:', preamble_text, re.IGNORECASE))
        has_output = bool(re.search(r'\bOutput\s*:', preamble_text, re.IGNORECASE))
        if not (has_input and has_output):
            issues.append(
                Issue(
                    file_path=file_path,
                    line_number=h1_line_no + 1,
                    rule_id="IOC004",
                    message="Missing Preamble Input/Output contract in header",
                    suggestion="Include 'Input: ... Output: ...' contract in preamble header",
                )
            )

        # Spine role skills must contain canonical sections 1..6 (STR020)
        present_nums = {s.canonical_num for s in sections if s.canonical_num is not None}
        for sec_idx in range(1, 7):
            if sec_idx not in present_nums:
                sec_name = CANONICAL_SECTION_NAMES[sec_idx]
                issues.append(
                    Issue(
                        file_path=file_path,
                        line_number=h1_line_no,
                        rule_id="STR020",
                        message=f"Missing required Spine functional section: Section {sec_idx} ({sec_name})",
                        suggestion=f"Include required Spine section '## {sec_idx}. {sec_name}'",
                    )
                )

        # Shared Section 1/5/6 contract checks on spine role skills
        self._check_common_section_contracts(file_path, sections, issues)

    def _check_root_sections(
        self,
        file_path: Path,
        sections: List[SectionInfo],
        h1_line_no: int,
        issues: List[Issue],
    ) -> None:
        root_headings = [s.heading for s in sections]
        required_root_patterns = [
            ("Construct Validity", re.compile(r'Construct\s+Validity', re.I)),
            ("Domain method routing", re.compile(r'Domain\s+method\s+routing', re.I)),
            ("Evidence basis", re.compile(r'Evidence\s+basis', re.I)),
        ]
        for name, pat in required_root_patterns:
            if not any(pat.search(h) for h in root_headings):
                issues.append(
                    Issue(
                        file_path=file_path,
                        line_number=h1_line_no,
                        rule_id="STR020",
                        message=f"Missing required root skill overview section: '{name}'",
                        suggestion=f"Include '## {name}' section in root SKILL.md",
                    )
                )

    def _check_placeholders(
        self,
        file_path: Path,
        all_lines: List[str],
        issues: List[Issue],
    ) -> None:
        for line_no, line in enumerate(all_lines, 1):
            m = PLACEHOLDER_PATTERN.search(line)
            if m:
                issues.append(
                    Issue(
                        file_path=file_path,
                        line_number=line_no,
                        rule_id="IOC005",
                        message=f"Vacuous placeholder detected: '{m.group(0)}'",
                        suggestion="Replace placeholder with concrete technical specification",
                    )
                )

    def _check_slogans(
        self,
        file_path: Path,
        all_lines: List[str],
        issues: List[Issue],
    ) -> None:
        for line_no, line in enumerate(all_lines, 1):
            matched_spans: List[Tuple[int, int]] = []
            for pat, replacement in BANNED_SLOGAN_PATTERNS:
                for m in pat.finditer(line):
                    start, end = m.span()
                    if any(s <= start < e or s < end <= e for s, e in matched_spans):
                        continue
                    matched_spans.append((start, end))
                    issues.append(
                        Issue(
                            file_path=file_path,
                            line_number=line_no,
                            rule_id="SLO001",
                            message=f"Deprecated Anti-Toy slogan or negative phrasing detected: '{m.group(0)}'",
                            suggestion=f"Upgrade to: '{replacement}'",
                        )
                    )

    def _check_links(
        self,
        file_path: Path,
        body_lines: List[Tuple[int, str]],
        issues: List[Issue],
    ) -> None:
        in_code = False
        fence = ""

        # Determine repository root containment
        in_repo = False
        resolved_root: Optional[Path] = None
        if self.library_root:
            resolved_root = self.library_root.resolve()
            try:
                file_path.resolve().relative_to(resolved_root)
                in_repo = True
            except ValueError:
                in_repo = False

        for line_no, line in body_lines:
            stripped = line.strip()
            if not in_code:
                if stripped.startswith("```") or stripped.startswith("~~~"):
                    in_code = True
                    fence = stripped[:3]
                    continue
            else:
                if stripped.startswith(fence):
                    in_code = False
                    fence = ""
                continue

            for m in MD_LINK_PATTERN.finditer(line):
                raw_target = m.group(2).strip()
                if not raw_target:
                    continue
                target_url = raw_target.split()[0]
                if not target_url:
                    continue
                if target_url.startswith(("http://", "https://", "mailto:", "ftp://")):
                    continue
                if target_url.startswith("#"):
                    continue

                path_part = target_url.split("#")[0]
                if not path_part:
                    continue

                resolved = (file_path.parent / path_part).resolve()

                # Check link escape (LNK002)
                if in_repo and resolved_root:
                    try:
                        resolved.relative_to(resolved_root)
                    except ValueError:
                        issues.append(
                            Issue(
                                file_path=file_path,
                                line_number=line_no,
                                rule_id="LNK002",
                                message=f"Markdown link target '{raw_target}' escapes repository root",
                                suggestion="Keep link targets within repository boundaries",
                            )
                        )
                        continue

                # Check broken relative link (LNK001)
                if not resolved.exists():
                    issues.append(
                        Issue(
                            file_path=file_path,
                            line_number=line_no,
                            rule_id="LNK001",
                            message=f"Broken relative markdown link target '{raw_target}' (resolved path does not exist: {resolved})",
                            suggestion="Target file does not exist; verify relative path",
                        )
                    )


def check_skill(
    file_path: Path,
    library_root: Optional[Path] = None,
    tier: Optional[str] = None,
) -> List[Issue]:
    """Convenience function to lint a single skill file."""
    linter = SkillLinter(library_root=library_root)
    return linter.lint_file(file_path, tier=tier)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Static contract linter for benchsage-skills."
    )
    parser.add_argument(
        "targets",
        nargs="*",
        type=Path,
        help="Target files or directories to lint. Defaults to entire benchsage-skills library.",
    )
    parser.add_argument(
        "--library-root",
        type=Path,
        default=None,
        help="Root path of benchsage-skills library.",
    )
    parser.add_argument(
        "--rule",
        type=str,
        default=None,
        help="Filter to specific rule ID (e.g. SLO001, STR001).",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Verbose progress output.",
    )
    args = parser.parse_args(argv)

    # 1. Determine library root
    lib_root = args.library_root
    if lib_root is None:
        lib_root = Path(__file__).resolve().parent.parent
    if not lib_root.exists() or not lib_root.is_dir():
        sys.stderr.write(f"Error: Invalid library root: {lib_root}\n")
        return 2

    # 2. Check rule filter if provided
    if args.rule and args.rule not in RULES:
        sys.stderr.write(f"Error: Unknown rule ID: {args.rule}\n")
        return 2

    # 3. Collect target files
    files_to_lint: List[Path] = []
    if args.targets:
        for t in args.targets:
            if not t.exists():
                sys.stderr.write(f"Error: Target path does not exist: {t}\n")
                return 2
            if t.is_file():
                files_to_lint.append(t)
            elif t.is_dir():
                skills = sorted(t.rglob("SKILL.md"))
                if skills:
                    files_to_lint.extend(skills)
                else:
                    mds = sorted(t.rglob("*.md"))
                    files_to_lint.extend(mds)
    else:
        files_to_lint = sorted(lib_root.rglob("SKILL.md"))

    unique_files = sorted(set(f.resolve() for f in files_to_lint))
    if not unique_files:
        if args.verbose:
            sys.stdout.write("No skill files found to lint.\n")
        return 0

    linter = SkillLinter(library_root=lib_root)
    all_issues: List[Issue] = []
    passed_files = 0
    failed_files = 0

    for file_path in unique_files:
        if args.verbose and args.format == "text":
            display_path = (
                file_path.relative_to(lib_root)
                if file_path.is_relative_to(lib_root)
                else file_path
            )
            print(f"Linting {display_path}...")
        issues = linter.lint_file(file_path)
        if args.rule:
            issues = [i for i in issues if i.rule_id == args.rule]

        if any(i.severity == Severity.ERROR for i in issues):
            failed_files += 1
        else:
            passed_files += 1
        all_issues.extend(issues)

    # 4. Output results
    total_files = len(unique_files)
    total_errors = sum(1 for i in all_issues if i.severity == Severity.ERROR)
    total_warnings = sum(1 for i in all_issues if i.severity == Severity.WARNING)

    if args.format == "json":
        data = {
            "total_files": total_files,
            "passed_files": passed_files,
            "failed_files": failed_files,
            "total_issues": len(all_issues),
            "errors": total_errors,
            "warnings": total_warnings,
            "issues": [i.to_dict() for i in all_issues],
        }
        print(json.dumps(data, indent=2))
    else:
        for issue in all_issues:
            rel_file = issue.file_path
            try:
                rel_file = issue.file_path.relative_to(lib_root)
            except ValueError:
                pass
            print(f"{rel_file}:{issue.line_number}: [{issue.rule_id}] {issue.message}")
            if issue.suggestion:
                print(f"  Suggestion: {issue.suggestion}")

        print(
            f"\nChecked {total_files} file(s): {total_errors} error(s), {total_warnings} warning(s) in {failed_files} file(s)."
        )
        if failed_files == 0:
            print("PASS: All skills passed contract lint checks.")
        else:
            print("FAIL: Contract lint errors discovered.")

    if total_errors > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
