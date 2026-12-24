import unittest

from interactive_score import score_task


TASK = {
    "task_id": "BI-01",
    "canvas": {"natural_width": 640, "natural_height": 360,
               "display_width": 1280, "display_height": 720},
    "max_clicks": 5,
}
ANSWER = {"targets": [
    {"id": "star", "x": 100, "y": 80, "radius": 24},
    {"id": "moon", "x": 500, "y": 280, "radius": 24},
]}


class InteractiveScoreTests(unittest.TestCase):
    def test_scaled_ordered_oracle(self):
        result = score_task(TASK, ANSWER, [
            {"tool": "click", "x": 200, "y": 160},
            {"tool": "click", "x": 1000, "y": 560},
            {"tool": "submit"},
        ])
        self.assertEqual(result["hits"], ["star", "moon"])
        self.assertEqual(result["success"], 1)

    def test_reverse_order_fails_even_when_both_targets_hit(self):
        result = score_task(TASK, ANSWER, [
            {"tool": "click", "x": 1000, "y": 560},
            {"tool": "click", "x": 200, "y": 160},
            {"tool": "submit"},
        ])
        self.assertEqual(result["hits"], ["moon", "star"])
        self.assertEqual(result["success"], 0)

    def test_invalid_nonfinite_and_out_of_bounds_actions_never_hit(self):
        result = score_task(TASK, ANSWER, [
            {"tool": "click", "x": float("nan"), "y": 2},
            {"tool": "click", "x": 1280, "y": 160},
            {"tool": "submit"},
        ])
        self.assertEqual(result["invalid_actions"], 2)
        self.assertEqual(result["hits"], [])
        self.assertEqual(result["success"], 0)

    def test_click_budget_is_enforced(self):
        actions = [{"tool": "click", "x": 900, "y": 400} for _ in range(6)]
        actions.append({"tool": "submit"})
        self.assertEqual(score_task(TASK, ANSWER, actions)["within_budget"], False)

    def test_post_submit_events_do_not_change_score_or_budget(self):
        actions = [{"tool": "click", "x": 200, "y": 160},
                   {"tool": "click", "x": 1000, "y": 560},
                   {"tool": "submit"}]
        expected = score_task(TASK, ANSWER, actions)
        actual = score_task(TASK, ANSWER, actions + [
            {"tool": "click", "x": 200, "y": 160} for _ in range(7)])
        self.assertEqual(actual, expected)

    def test_invalid_tool_attempts_consume_declared_action_budget(self):
        task = dict(TASK, max_actions=3)
        result = score_task(task, ANSWER, [
            {"tool": "undeclared"},
            {"tool": "click", "x": 200, "y": 160},
            {"tool": "click", "x": 1000, "y": 560},
            {"tool": "submit"}])
        self.assertEqual(result["invalid_actions"], 1)
        self.assertFalse(result["within_budget"])
        self.assertEqual(result["success"], 0)

    def test_correct_clicks_without_submit_fail(self):
        result = score_task(TASK, ANSWER, [
            {"tool": "click", "x": 200, "y": 160},
            {"tool": "click", "x": 1000, "y": 560}])
        self.assertEqual(result["success"], 0)


if __name__ == "__main__":
    unittest.main()
