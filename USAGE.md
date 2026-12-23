
## Check the recorded behavior

From the repository root with Python 3.12, run the following commands individually. The checker uses only the standard library.

| Command | Expected result |
|---|---|
| `python -B trace_check.py baseline.jsonl` | 168 comparisons from 32 clients match. Exit 0. |
| `python -B trace_check.py` | Hold. All 32 lost region. Twenty returned identical results. Exit 2. |
| `python -B trace_check.py --candidate merged` | The bounded repair matches 32 recorded cases. Exit 0. |
| `python -B trace_check.py redirect.jsonl` | Hold. Both success flags are true, but the URL, request count and write log differ. Exit 2. |
| `python -B -m unittest -v` | Run 26 Python tests, including a temporary loopback service. |
| `python -B build.py` | Rebuild the standalone replay from the template and records. |
| `node test_ui.js` | Optional Node.js logic checks for both decisions, 32 clients and two migration states. Also checks five reservation states. Uses a simulated document, without browser rendering. |

Any comparison difference gives exit 2. Invalid evidence gives exit 1. Only exit 0 means the supplied observations matched. Never use this result alone to approve deployment.

## Try another recorded contract

Use a separate, sanitized JSON Lines file with one object per case. Supply a case ID in `id`, a reference trace in `legacy` and a replacement trace in `reviewed`. Optional `merged` is the repair. Other top-level study flags are ignored. Provide a separate expected ID list, one per line, in the same basename with extension .ids or pass --ids. Derive the list in advance from the intended test plan. Matching against a list generated from a truncated input cannot recover missing cases.

Each trace requires exactly three keys. See redirect.jsonl for a complete example.

- answer is [boolean success, final URL string, response body string].
- requests is a nonempty ordered list. Each entry has method (GET, HEAD or POST), path without query, body and query (ordered list of string pairs). Repeated keys retain order.
- writes is an ordered list of [destination, body] string pairs.

Compare decoded observations only. A difference in ordering is flagged for review even if the application permits it. Trace capture, provenance verification, errors, headers, timing, raw encoding, signed URLs and live services are outside this checker. Use only trusted synthetic inputs. Identifiers and missing field names appear in reports.

## Interpretation and provenance

The baseline pairs the legacy and list-aware deterministic rule in the saved assessment and reserve records. Elapsed times and null error fields were dropped after checking for errors. The boundary file is a verbatim copy of the separate pre-existing-query challenge. The redirect example is the post-02 jump case from the exhaustive matrix with choices stop/raw/eager/lt400. It is separate from the list-aware rule. Do not add these counts together.

The data comes from one synthetic generator. The 32 cases are a deliberately selected challenge and do not estimate production prevalence. Combining distinct query keys worked here. Key collisions, repeated keys in the repair, signed URLs and encoding differences require separate decisions. Automatic migration stays on hold. The SDK checks replay historical observations. The inventory tests run a separate local service.

Khaled Ahmed defined the product question and constraints. AI assistance supported experiment design, implementation, verification and writing. External replication and user validation remain open.
