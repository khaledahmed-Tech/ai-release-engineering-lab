# Can the checker catch a wrong reservation?

This second contract is specified separately from the Python SDK migration. It is an internal transfer test by the same project, with deliberately constructed defects. It is neither external replication nor a comparison of coding models.

## Rules fixed before implementation

For a single order, reserve two units of SKU 017 at the west warehouse by one POST. The client receives a success flag, a stable endpoint and a constant acknowledgement. The service records a write for each received POST. A missing warehouse defaults to east. The query also carries a reason. Query order makes no difference to this service. No real inventory exists.

| Case | Business expectation | Expected trace comparison |
|---|---|---|
| unchanged | One correct reservation | Match |
| default-site | One reservation in the wrong warehouse | Hold for changed query and write |
| quantity | Wrong quantity | Hold for changed body and write |
| duplicate | Two identical reservations | Hold for extra request and write |
| reordered | One correct reservation | Hold for ordered query difference only |

All five responses should appear identical to their paired controls. A missing detection for any of the three incorrect reservations stops the candidate. A flag on reordered parameters shows why a trace difference needs interpretation. Do not silently sort keys. Key order and repetitions can matter for other clients.

Verify the writes with a separate postcondition that uses the known order, location and quantity, without consulting the comparator. A header-dependent contract is out of scope. Reject traces that include unsupported fields. A collector that omits relevant fields can still hide failures.

## Results

The local run produced the expected five outcomes. All five pairs returned identical acknowledgements. Comparing the ledger alone identified the three incorrect reservations. Comparing all recorded fields additionally flagged the reordered query. For this particular service, treating every flagged trace as a broken business outcome would overcount by one. The distinction is central to the experiment.

The tests regenerate observations using Python’s HTTP client and a temporary server. The browser reads the saved outcomes. It never sends an order. The inventory example is separate from the historical migration counts.
