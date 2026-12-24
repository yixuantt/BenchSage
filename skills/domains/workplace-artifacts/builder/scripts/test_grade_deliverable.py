import json
import tempfile
import unittest
from pathlib import Path

from grade_deliverable import grade

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SPEC = json.loads((ASSETS / "expense_task_spec.json").read_text())


class GradeDeliverableTests(unittest.TestCase):
    def test_reference_fixture_is_full_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "review.json"
            target.write_bytes((ASSETS / "expense_submission_valid.json").read_bytes())
            result = grade(SPEC, Path(tmp))
        self.assertEqual((result["earned"], result["possible"], result["score"]), (10, 10, 1.0))

    def test_boundary_wrong_threshold_fails_semantic_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "review.json"
            target.write_bytes((ASSETS / "expense_submission_boundary.json").read_bytes())
            result = grade(SPEC, Path(tmp))
        self.assertTrue(result["gate_pass"])
        self.assertEqual(result["earned"], 7)
        self.assertFalse(result["checks"][1]["hit"])

    def test_missing_required_output_gate_scores_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = grade(SPEC, Path(tmp))
        self.assertFalse(result["gate_pass"])
        self.assertEqual(result["earned"], 0)

    def test_missing_top_level_key_gate_scores_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "review.json").write_bytes((ASSETS / "expense_submission_invalid.json").read_bytes())
            result = grade(SPEC, Path(tmp))
        self.assertFalse(result["gate_pass"])
        self.assertIn("missing top-level keys", result["gate_reason"])


if __name__ == "__main__":
    unittest.main()
