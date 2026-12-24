import json
import unittest
from pathlib import Path

from score_compositional import score


FIXTURE = Path(__file__).parents[1] / "assets" / "synthetic_graph.json"


class CompositionScoringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_complete_answer_and_proof(self):
        result = score(self.data["task"], self.data["passages"], self.data["submission"])
        self.assertEqual(result, {
            "answer_exact": 1,
            "evidence_precision": 1.0,
            "evidence_recall": 1.0,
            "evidence_f1": 1.0,
            "grounded_success": 1,
        })

    def test_correct_answer_missing_one_proof_edge(self):
        result = score(self.data["task"], self.data["passages"], self.data["boundary_submission"])
        self.assertEqual(result["answer_exact"], 1)
        self.assertEqual(result["evidence_recall"], 0.5)
        self.assertEqual(result["grounded_success"], 0)

    def test_irrelevant_citation_reduces_precision(self):
        submission = {"final_answer": "Delta", "cited_evidence": ["d01#p1", "d02#p1", "d03#p1"]}
        result = score(self.data["task"], self.data["passages"], submission)
        self.assertAlmostEqual(result["evidence_precision"], 2 / 3)
        self.assertEqual(result["evidence_recall"], 1.0)
        self.assertEqual(result["grounded_success"], 0)

    def test_unknown_citation_is_rejected(self):
        submission = {"final_answer": "Delta", "cited_evidence": ["missing#p1"]}
        with self.assertRaisesRegex(ValueError, "unknown evidence"):
            score(self.data["task"], self.data["passages"], submission)

    def test_duplicate_citation_is_rejected(self):
        submission = {"final_answer": "Delta", "cited_evidence": ["d01#p1", "d01#p1"]}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            score(self.data["task"], self.data["passages"], submission)

    def test_wrong_answer_with_full_proof_is_not_grounded_success(self):
        submission = {"final_answer": "Harbor", "cited_evidence": ["d01#p1", "d02#p1"]}
        result = score(self.data["task"], self.data["passages"], submission)
        self.assertEqual(result["answer_exact"], 0)
        self.assertEqual(result["evidence_recall"], 1.0)
        self.assertEqual(result["grounded_success"], 0)


if __name__ == "__main__":
    unittest.main()
