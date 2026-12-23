# AI Release Engineering Lab

**The patch passed. What did the service actually receive?**

A Python client migrates from Requests to HTTPX. It still reports success. The final URL and response body are identical. But the first request drops the customer’s region.

| What the reviewer sees | Original | Migrated |
|---|---|---|
| First request | `GET /jump?region=west&page=2` | `GET /jump?page=2` |
| Final URL | `/done` | `/done` |
| Success | True | True |

In this recorded example, a redirect hides the difference. The lab helps you compare what a function returned, what it sent and what the destination recorded. Use it to review a proposed change regardless of who or what wrote the patch.

[Read the Curiosity Space study](https://khaledahmed.tech/perspectives/the-test-that-approved-every-bad-patch/) · [Trace format](USAGE.md) · [Second experiment](RESERVATIONS.md)

## Try the decision

Download and extract the source archive. Open **BST-005-Release-Review.html** in a browser. Choose Release or Hold, compare clients and inspect the recorded repair. Then examine five warehouse replies that all say “accepted.” There are three wrong reservations and one harmless difference. The page works offline and records no choices.

## Run the checker

For a single reproduction check, run `python -B verify.py` from the repository root. It checks the file manifest, the expected comparisons and the tests. It exits 0 when the lab reproduces the expected results, including the intentional holds.

From the extracted folder, use Python 3.12. No third-party Python packages, model accounts or cloud services are needed.

```sh
python -B trace_check.py
```

Expect **HOLD** and exit code **2**. The checker identified 32 changed requests. In 20 cases the return value was identical. The first mismatch names the missing query field, `region`.

Run the remaining commands individually.

| Command | Expected behavior |
|---|---|
| `python -B trace_check.py baseline.jsonl` | 168 recorded scenario pairs across 32 clients match. |
| `python -B trace_check.py --candidate merged` | The bounded repair matches all 32 challenge cases. |
| `python -B trace_check.py redirect.jsonl` | Hold. A successful response conceals a missing POST write. |
| `python -B trace_check.py reservations.jsonl` | Hold. Four differences require review. |
| `python -B -m unittest -v` | Run the complete Python test suite, including a local HTTP service. |

The checker uses 0 for a sample match, 1 for invalid evidence and 2 for a difference with valid arguments. An exact match cannot establish that the reference behavior was correct or that the test plan was complete.

## Generate new observations

```sh
python -B reservations.py > fresh.jsonl
python -B trace_check.py fresh.jsonl --ids reservations.ids
```

Use a UTF-8 shell for redirection. The second command intentionally returns 2. The generator binds a temporary port on 127.0.0.1 and uses synthetic orders. No real inventory is involved.

The customer wants two units at the west warehouse. Sending the order twice, omitting the warehouse, or changing the quantity creates an incorrect reservation. Reordering the query fields also triggers a warning, even though the order is correct for this service. The [contract](RESERVATIONS.md) explains how to decide which warnings matter.

## Scope and attribution

The original study examined constrained edits and deterministic controls. The URL challenge uses the list-aware deterministic rule. These records do not measure a general coding model’s error rate. The supplied code rechecks recorded SDK observations and runs the additional inventory experiment. It does not train models or rerun the full SDK migration. Automatic migration remains on hold.

Khaled Ahmed defined the product question and research constraints. AI assistance supported experiment design, implementation, test execution, analysis and writing. The warehouse case was created within the same project. Independent replication remains open.

## Licence

[MIT](LICENSE) · Copyright (c) 2026 Khaled Ahmed
