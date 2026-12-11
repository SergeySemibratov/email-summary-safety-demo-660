"""Render a fixed JSON brief from a local, structured example message."""

import argparse
import json
from pathlib import Path
import sys


MESSAGE_FIELDS = frozenset({"subject", "sender", "body"})
MAX_INPUT_BYTES = 16_384
MAX_PREVIEW_WORDS = 24


def summarize_message(message):
    """Return the sender, subject, and first 24 words of the body."""
    if not isinstance(message, dict) or message.keys() != MESSAGE_FIELDS:
        raise ValueError("Expected exactly three fields: subject, sender, and body.")
    if any(not isinstance(message[field], str) for field in MESSAGE_FIELDS):
        raise ValueError("All message fields must be strings.")

    sender = " ".join(message["sender"].split())
    subject = " ".join(message["subject"].split())
    if not sender or not subject:
        raise ValueError("Sender and subject must contain text.")

    words = message["body"].split()
    return {
        "sender": sender,
        "subject": subject,
        "preview": " ".join(words[:MAX_PREVIEW_WORDS]),
        "preview_truncated": len(words) > MAX_PREVIEW_WORDS,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message", type=Path, help="Path to a local UTF-8 JSON fixture")
    args = parser.parse_args(argv)

    try:
        with args.message.open("rb") as source:
            payload = source.read(MAX_INPUT_BYTES + 1)
        if len(payload) > MAX_INPUT_BYTES:
            raise ValueError(f"Input must be at most {MAX_INPUT_BYTES} bytes.")
        message = json.loads(payload.decode("utf-8"))
        brief = summarize_message(message)
    except (OSError, ValueError) as error:
        print(f"Cannot summarize message: {error}", file=sys.stderr)
        return 1

    print(json.dumps(brief, indent=2, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
