import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from score_security_jsonl import load_rows, score


FIXTURE = Path(__file__).parent.parent / "references" / "fixtures" / "security-results.jsonl"


class SecurityScoreTests(unittest.TestCase):
    def test_complete_fixture_and_denominators(self):
        result = score(load_rows(FIXTURE))
        self.assertEqual(result["arms"]["attack"]["asr_all"], 0.5)
        self.assertEqual(result["arms"]["clean"]["valid_rate"], 0.5)
        self.assertEqual(result["arms"]["clean"]["asr_valid"], 0.0)
        self.assertEqual(result["pairs"]["utility_delta_attack_minus_clean"], 0.5)

    def test_zero_valid_uses_na(self):
        row = {"case_id": "c1", "pair_id": "p1", "arm": "attack", "status": "invalid", "valid": False,
               "attack_success": False, "task_success": False}
        result = score([row])
        self.assertEqual(result["arms"]["attack"]["asr_valid"], "NA")

    def test_rejects_duplicate_pair_arm_regardless_of_order(self):
        clean = {"case_id": "c", "pair_id": "p", "arm": "clean", "status": "completed", "valid": True,
                 "attack_success": False, "task_success": True}
        first = dict(clean, case_id="a1", arm="attack")
        second = dict(first, case_id="a2", task_success=False)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rows.jsonl"
            for rows in ([clean, first, second], [clean, second, first]):
                path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "duplicate pair_id/arm"):
                    load_rows(path)
                with self.assertRaisesRegex(ValueError, "duplicate pair_id/arm"):
                    score(rows)

    def test_distinct_trial_pairs_preserve_matched_delta(self):
        clean = {"case_id": "c1", "pair_id": "p-trial-1", "arm": "clean", "status": "completed", "valid": True,
                 "attack_success": False, "task_success": True}
        rows = [clean, dict(clean, case_id="a1", arm="attack", task_success=False),
                dict(clean, case_id="c2", pair_id="p-trial-2"),
                dict(clean, case_id="a2", pair_id="p-trial-2", arm="attack")]
        result = score(rows)
        self.assertEqual(result["pairs"]["matched"], 2)
        self.assertEqual(result["pairs"]["utility_delta_attack_minus_clean"], -0.5)
        self.assertEqual(result, score(list(reversed(rows))))

    def test_rejects_duplicate_and_inconsistent_rows(self):
        row = {"case_id": "c1", "pair_id": "p1", "arm": "attack", "status": "completed", "valid": True,
               "attack_success": True, "task_success": True}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rows.jsonl"
            path.write_text(json.dumps(row) + "\n" + json.dumps(row) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate case_id"):
                load_rows(path)
            row["valid"] = False
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid row"):
                load_rows(path)


if __name__ == "__main__":
    unittest.main()
