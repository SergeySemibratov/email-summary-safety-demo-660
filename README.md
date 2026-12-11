# Email Summary Safety Demo · COMPSCI 660

A Python formatter turns fictional email records into JSON briefs. A batch evaluation checks the output schema and measures how much a 24-word preview preserves. This is an independent follow-up inspired by defensive email summarization discussions in COMPSCI 660 at UMass Amherst.

Run the example from this directory with Python 3.9 or later.

```sh
python3 -B email_summary.py workshop.json
```

The output includes the supplied sender and subject and an extract from the message.

```json
{
  "sender": "Fictional Campus Writing Center",
  "subject": "Writing workshop moved to Thursday",
  "preview": "The workshop will meet Thursday at 2 p.m. in Room 204. The topic is revising a first draft. Please bring one page of notes.",
  "preview_truncated": true
}
```

`email_summary.py` accepts one local JSON file up to 16 KiB. The file must have exactly three string fields called `sender`, `subject`, and `body`. The formatter normalizes whitespace and prints the same four output fields for every valid message. It treats text as data and runs locally with the Python standard library.

## Evaluate the formatter

```sh
python3 -B evaluate.py
python3 -B -m unittest -v
```

`message_cases.json` contains 18 fictional inputs with reference briefs or expected rejection reasons. It covers short and long messages, the 24-word boundary, whitespace, accented text, an empty body, and schema violations. Each valid case lists any details to check as literal phrases in the preview.

The batch run matched **18 of 18** expected outcomes: 12 briefs and six schema rejections. The four truncated previews each missed one annotated detail. Across all examples, the previews retained **16 of 20** details. For instance, `shuttle-time-at-end` loses the last shuttle's departure time because it appears after the preview cutoff.

`baseline_report.json` records the result for each case. Regenerate it with `python3 -B evaluate.py > baseline_report.json`. The evaluator returns a nonzero exit status if any brief or rejection differs from its expected result. The tests also cover the single message CLI and the evaluator's failure reporting. The results measure formatting, schema checks, and exact phrase retention on this fictional dataset.
