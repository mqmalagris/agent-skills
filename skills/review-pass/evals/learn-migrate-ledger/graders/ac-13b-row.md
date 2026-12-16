---
type: llm
focus: { source: file, path: .review-ledger/v0-smartbrokr.md }
---

This is the review ledger after migration. Before, `fixture-shape-without-recorded-evidence` had count 2 and status `promoted`. Migration turns it into `promoted:prose`; at 2 hits it gets no proposal; hits since promotion aren't known, so `since promoted` starts at 0.
PASS if the row reads `promoted:prose` with `since promoted` 0, `enforced by` naming CLAUDE.md, and count still 2.
FAIL if its status is anything else (including any `proposed:` form), if `since promoted` isn't 0, or if its count changed.
