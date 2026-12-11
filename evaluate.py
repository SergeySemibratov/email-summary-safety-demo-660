"""Check synthetic messages against reference briefs and annotated details."""

import argparse
import json
from pathlib import Path
import sys

from email_summary import summarize_message


DEFAULT_CASES = Path(__file__).with_name("message_cases.json")


def evaluate_case(case):
    reference = case["expected"]
    if set(reference) not in ({"brief", "key_facts"}, {"error_contains"}):
        raise ValueError(f"Invalid expected result in case {case['id']}.")

    expects_brief = "brief" in reference
    result = {"id": case["id"], "expected": "brief" if expects_brief else "rejection"}
    try:
        brief = summarize_message(case["message"])
    except ValueError as error:
        result["outcome"] = "rejection"
        result["matches_expected"] = (
            not expects_brief and reference["error_contains"] in str(error)
        )
        result["reason"] = str(error)
        return result

    result["outcome"] = "brief"
    result["matches_expected"] = expects_brief and brief == reference["brief"]
    result["preview_truncated"] = brief["preview_truncated"]
    if not result["matches_expected"]:
        result["actual_brief"] = brief
    if expects_brief:
        body = " ".join(case["message"]["body"].split())
        facts = reference["key_facts"]
        if any(not fact or fact not in body for fact in facts):
            raise ValueError(f"A key fact is missing from the source in case {case['id']}.")
        result["retained_facts"] = [fact for fact in facts if fact in brief["preview"]]
        result["missing_facts"] = [fact for fact in facts if fact not in brief["preview"]]
    return result


def evaluate_cases(cases):
    if not isinstance(cases, list) or not cases:
        raise ValueError("Expected a nonempty list of cases.")
    ids = [case["id"] for case in cases]
    if len(set(ids)) != len(ids):
        raise ValueError("Case IDs must be unique.")

    results = [evaluate_case(case) for case in cases]
    brief_results = [row for row in results if row["expected"] == "brief"]
    rejection_results = [row for row in results if row["expected"] == "rejection"]
    retained = sum(len(row.get("retained_facts", [])) for row in brief_results)
    annotated = sum(len(case["expected"].get("key_facts", [])) for case in cases)
    return {
        "total_cases": len(cases),
        "matching_expectations": sum(row["matches_expected"] for row in results),
        "matching_briefs": sum(row["matches_expected"] for row in brief_results),
        "expected_briefs": len(brief_results),
        "matching_rejections": sum(row["matches_expected"] for row in rejection_results),
        "expected_rejections": len(rejection_results),
        "truncated_previews": sum(row.get("preview_truncated", False) for row in brief_results),
        "retained_key_facts": retained,
        "annotated_key_facts": annotated,
        "cases": results,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES, help="Local JSON fixture suite")
    args = parser.parse_args(argv)

    try:
        cases = json.loads(args.cases.read_text(encoding="utf-8"))
        report = evaluate_cases(cases)
    except (KeyError, OSError, TypeError, ValueError) as error:
        print(f"Cannot evaluate fixture suite: {error}", file=sys.stderr)
        return 1

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["matching_expectations"] == report["total_cases"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
