from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from evaluate import DEFAULT_CASES, evaluate_cases, main


class EvaluationTests(unittest.TestCase):
    def test_current_fixture_suite_matches_checked_report(self):
        cases = json.loads(DEFAULT_CASES.read_text(encoding="utf-8"))
        baseline = DEFAULT_CASES.with_name("baseline_report.json")
        report = evaluate_cases(cases)

        self.assertEqual(report, json.loads(baseline.read_text(encoding="utf-8")))
        self.assertEqual(report["matching_expectations"], report["total_cases"])
        shuttle_case = next(row for row in report["cases"] if row["id"] == "shuttle-time-at-end")
        self.assertIn("last westbound shuttle now leaves at 8:45 p.m.", shuttle_case["missing_facts"])

    def test_cli_exits_nonzero_after_brief_mismatch(self):
        case = {
            "id": "changed-room",
            "message": {"sender": "Fictional Studio", "subject": "Meeting", "body": "Room 15."},
            "expected": {
                "brief": {
                    "sender": "Fictional Studio",
                    "subject": "Meeting",
                    "preview": "Room 10.",
                    "preview_truncated": False,
                },
                "key_facts": ["Room 15"],
            },
        }
        output = StringIO()
        with TemporaryDirectory() as directory:
            fixture_file = Path(directory) / "cases.json"
            fixture_file.write_text(json.dumps([case]), encoding="utf-8")
            with redirect_stdout(output):
                self.assertEqual(main(["--cases", str(fixture_file)]), 1)

        report = json.loads(output.getvalue())
        self.assertEqual(report["matching_expectations"], 0)
        self.assertEqual(report["cases"][0]["actual_brief"]["preview"], "Room 15.")

    def test_wrong_rejection_reason_does_not_count_as_a_match(self):
        report = evaluate_cases([{
            "id": "missing-fields",
            "message": {"subject": "Meeting"},
            "expected": {"error_contains": "must contain text"},
        }])

        self.assertEqual(report["matching_rejections"], 0)
        self.assertEqual(report["cases"][0]["outcome"], "rejection")


if __name__ == "__main__":
    unittest.main()
