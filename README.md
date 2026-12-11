# Email Summary Safety Demo · COMPSCI 660

This command-line demo turns a fictional email into a small JSON brief. It shows how to keep message text inside a fixed output format. The program takes the first 24 words of the body and sets a flag when it omits words. It uses only the Python standard library.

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

The program reads one local fixture and prints JSON. Input must have exactly three string fields called `sender`, `subject`, and `body`. The same four output fields are used for every valid message. Text stays inside values, and no part of it is evaluated or executed. The demo has no email account connection, network calls, or agent actions.

Run the tests with `python3 -B -m unittest -v`. They check the example output, the handling of free text, and rejection of data outside the input schema and file size limit.

This is an independent follow-up inspired by discussions of defensive email summarization in COMPSCI 660 at UMass Amherst. The example is fictional. The preview is deterministic and extractive, so it can miss key details later in a message. The project does not benchmark an LLM or measure how a deployed system handles prompt injection.
