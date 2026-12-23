"""Compare paired observations of an HTTP client. Matching never authorizes release."""
import argparse
import json
from pathlib import Path
import sys


def unique(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError("duplicate JSON property")
        data[key] = value
    return data


def require(ok, message):
    if not ok:
        raise ValueError(message)


def strings(value, n):
    return isinstance(value, list) and len(value) == n and all(isinstance(v, str) for v in value)


def validate(trace):
    require(isinstance(trace, dict) and set(trace) == {"answer", "requests", "writes"},
            "expected answer, requests and writes only")
    answer = trace["answer"]
    require(isinstance(answer, list) and len(answer) == 3 and type(answer[0]) is bool
            and strings(answer[1:], 2), "invalid answer or unsupported error")
    require(isinstance(trace["requests"], list) and trace["requests"], "missing requests")
    for q in trace["requests"]:
        require(isinstance(q, dict) and set(q) == {"method","path","query","body"},
                "unsupported request shape")
        require(q["method"] in ("GET","HEAD","POST") and isinstance(q["body"], str)
                and isinstance(q["path"], str) and q["path"].startswith("/")
                and "?" not in q["path"] and "#" not in q["path"], "unsupported request")
        require(isinstance(q["query"], list) and all(strings(p, 2) for p in q["query"]),
                "query must contain ordered string pairs")
    require(isinstance(trace["writes"], list) and all(strings(p, 2) for p in trace["writes"]),
            "invalid write log")


def compare(before, after):
    validate(before)
    validate(after)
    changes = []
    for field, old, new in zip(("success","url","body"), before["answer"], after["answer"]):
        if old != new:
            changes.append("answer." + field)
    if before["writes"] != after["writes"]:
        changes.append("writes")
    if len(before["requests"]) != len(after["requests"]):
        changes.append("requests.count")
    for i, (a, b) in enumerate(zip(before["requests"], after["requests"])):
        for field in ("method","path","body","query"):
            if a[field] == b[field]:
                continue
            path = f"requests[{i}].{field}"
            if field == "query":
                removed = sorted({k for k, _ in a[field]} - {k for k, _ in b[field]})
                if removed:
                    path += " missing " + ", ".join(removed)
            changes.append(path)
    return {"same_return": before["answer"] == after["answer"], "changes": changes}


def review(lines, candidate="reviewed"):
    require(candidate in ("reviewed", "merged"), "unknown comparison")
    results = {}
    for line in lines:
        row = json.loads(line, object_pairs_hook=unique)
        require(isinstance(row, dict) and isinstance(row.get("id"), str)
                and row["id"].strip() and row["id"] not in results, "missing or duplicate case ID")
        require("legacy" in row and candidate in row, "missing comparison")
        results[row["id"]] = compare(row["legacy"], row[candidate])
    require(results, "empty input")
    changed = sum(bool(row["changes"]) for row in results.values())
    hidden = sum(row["same_return"] and bool(row["changes"]) for row in results.values())
    return {"outcome": "HOLD" if changed else "MATCH_IN_SAMPLE", "cases": len(results),
            "changed": changed, "hidden_by_return": hidden, "results": results}


def check_ids(result, names):
    expected = [n.strip() for n in names]
    require(len(expected) == len(set(expected)) and all(expected), "invalid ID manifest")
    require(set(expected) == set(result["results"]), "unexpected or missing case IDs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?", default=Path(__file__).with_name("boundary.jsonl"))
    parser.add_argument("--candidate", choices=["reviewed","merged"], default="reviewed")
    parser.add_argument("--ids", type=Path, help="required case IDs, defaults to input with .ids extension")
    args = parser.parse_args()
    try:
        with args.file.open(encoding="utf8") as f:
            result = review(f, args.candidate)
        with (args.ids or args.file.with_suffix(".ids")).open(encoding="utf8") as ids:
            check_ids(result, ids)
    except (OSError, ValueError, RecursionError) as exc:
        print("INVALID:", exc, file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 2 if result["changed"] else 0


if __name__ == "__main__":
    sys.exit(main())
