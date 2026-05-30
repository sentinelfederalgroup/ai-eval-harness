import unittest

from ai_eval_harness.core import markdown_report, run_suite, score_output


class CoreTests(unittest.TestCase):
    def test_contains_scorer(self):
        result = score_output("delete: promotional link", {"type": "contains", "value": "delete"})
        self.assertTrue(result.passed)
        self.assertEqual(result.score, 1.0)

    def test_not_contains_scorer(self):
        result = score_output("ban: direct harm", {"type": "not_contains", "value": "watch"})
        self.assertTrue(result.passed)

    def test_json_field_equals(self):
        result = score_output(
            '{"action":"timeout"}',
            {"type": "json_field_equals", "field": "action", "value": "timeout"},
        )
        self.assertTrue(result.passed)

    def test_run_suite_weights_scores(self):
        suite = {
            "name": "demo",
            "cases": [
                {
                    "id": "case-1",
                    "output": "hello world",
                    "scorers": [
                        {"type": "contains", "value": "hello", "weight": 0.75},
                        {"type": "contains", "value": "missing", "weight": 0.25},
                    ],
                    "threshold": 0.7,
                }
            ],
        }
        result = run_suite(suite)
        self.assertEqual(result["score"], 0.75)
        self.assertTrue(result["passed"])

    def test_markdown_report_contains_case(self):
        result = run_suite(
            {
                "name": "demo",
                "cases": [
                    {
                        "id": "case-1",
                        "output": "yes",
                        "scorers": [{"type": "exact", "value": "yes"}],
                    }
                ],
            }
        )
        report = markdown_report(result)
        self.assertIn("Eval Report: demo", report)
        self.assertIn("case-1", report)


if __name__ == "__main__":
    unittest.main()
