import unittest

from score_core import aspect_recall, delta_f1, ndcg_at_k, retrieval_scores, weighted_checklist


class ScoreCoreTests(unittest.TestCase):
    def test_retrieval_and_aspect_scores_match_worked_case(self):
        returned = ["P02", "P04", "P01"]
        scores = retrieval_scores(returned, ["P02", "P03", "P04"], 3)
        self.assertAlmostEqual(scores["precision_at_k"], 2 / 3)
        self.assertAlmostEqual(scores["precision_returned"], 2 / 3)
        self.assertAlmostEqual(scores["recall_at_k"], 2 / 3)
        qrels = {"change": ["P02"], "cause": ["P03"], "experiment": ["P04"]}
        self.assertAlmostEqual(aspect_recall(returned, qrels, 3), 2 / 3)

    def test_empty_retrieval_and_duplicate_guard(self):
        self.assertEqual(retrieval_scores([], ["P1"], 3)["precision_at_k"], 0)
        self.assertEqual(retrieval_scores([], ["P1"], 3)["recall_at_k"], 0)
        with self.assertRaises(ValueError):
            retrieval_scores(["P1", "P1"], ["P1"], 2)

    def test_ndcg_rank_order(self):
        self.assertAlmostEqual(ndcg_at_k(["a", "b"], {"a": 2, "b": 1}, 2), 1.0)
        self.assertLess(ndcg_at_k(["b", "a"], {"a": 2, "b": 1}, 2), 1.0)

    def test_weighted_checklist_and_unknown(self):
        criteria = [{"id": "a", "weight": 2}, {"id": "b", "weight": 3}]
        got = weighted_checklist(criteria, {"a": 1, "b": 0.5})
        self.assertAlmostEqual(got["score"], 3.5 / 5)
        self.assertEqual(got["unknown_count"], 0)
        got = weighted_checklist(criteria, {"a": 1, "b": "unknown"})
        self.assertAlmostEqual(got["score"], 1)
        self.assertEqual(got["unknown_count"], 1)

    def test_checklist_rejects_omission_extra_and_duplicate_ids(self):
        criteria = [{"id": "a", "weight": 2}, {"id": "b", "weight": 3}]
        for verdicts in [{"a": 1}, {"a": 1, "b": 0, "c": 1}]:
            with self.assertRaises(ValueError):
                weighted_checklist(criteria, verdicts)
        with self.assertRaises(ValueError):
            weighted_checklist([criteria[0], criteria[0]], {"a": 1})

    def test_checklist_rejects_empty_and_preserves_explicit_unknown(self):
        with self.assertRaises(ValueError):
            weighted_checklist([], {})
        criteria = [{"id": "a", "weight": 2}, {"id": "b", "weight": 3}]
        self.assertEqual(weighted_checklist(criteria, {"a": "unknown", "b": "unknown"}), {"score": 0.0, "unknown_count": 2})
        with self.assertRaises(ValueError):
            weighted_checklist(criteria, {"a": True, "b": 0})

    def test_delta_false_positive_and_exact_match(self):
        expected = [("projects", "P7", "budget_usd", 42000)]
        self.assertEqual(delta_f1(expected, expected)["f1"], 1)
        scored = delta_f1(expected, expected + [("projects", "P8", "phase", "active")])
        self.assertEqual((scored["tp"], scored["fp"], scored["fn"]), (1, 1, 0))
        self.assertAlmostEqual(scored["precision"], 0.5)


if __name__ == "__main__":
    unittest.main()
