from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from email_summary import main, summarize_message


EXAMPLE_PATH = Path(__file__).parent / "workshop.json"


class EmailSummaryTests(unittest.TestCase):
    def test_cli_prints_fixed_brief_from_fixture(self):
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main([str(EXAMPLE_PATH)]), 0)

        self.assertEqual(json.loads(output.getvalue()), {
            "sender": "Fictional Campus Writing Center",
            "subject": "Writing workshop moved to Thursday",
            "preview": "The workshop will meet Thursday at 2 p.m. in Room 204. "
                       "The topic is revising a first draft. Please bring one page of notes.",
            "preview_truncated": True,
        })

    def test_free_text_stays_in_the_preview(self):
        message = {
            "sender": "Fictional Study Group",
            "subject": "Today’s agenda",
            "body": 'The handout includes a section called "Next steps".\nSee page 2.',
        }
        brief = summarize_message(message)

        self.assertEqual(brief, {
            "sender": message["sender"],
            "subject": message["subject"],
            "preview": 'The handout includes a section called "Next steps". See page 2.',
            "preview_truncated": False,
        })

    def test_rejects_missing_extra_or_structured_fields(self):
        message = {"subject": "Meeting", "sender": "Study Group", "body": "Room 8."}
        invalid_messages = (
            [message],
            {"subject": "Meeting", "body": "Room 8."},
            {**message, "tags": ["schedule"]},
            {**message, "body": {"text": "Room 8."}},
        )
        for invalid in invalid_messages:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    summarize_message(invalid)

    def test_oversized_input_fails_without_a_brief(self):
        output, errors = StringIO(), StringIO()
        with TemporaryDirectory() as directory:
            path = Path(directory) / "large-message.json"
            path.write_text(json.dumps({
                "subject": "Workshop reminder",
                "sender": "Fictional Campus Writing Center",
                "body": "Workshop notes. " * 2000,
            }), encoding="utf-8")
            with redirect_stdout(output), redirect_stderr(errors):
                self.assertEqual(main([str(path)]), 1)

        self.assertEqual(output.getvalue(), "")
        self.assertIn("Input must be at most", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
