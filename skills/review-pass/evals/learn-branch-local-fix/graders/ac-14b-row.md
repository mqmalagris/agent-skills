---
type: llm
focus: { source: file, path: .review-ledger/shop-api.md }
---

This is the review ledger after step 7. The fix changes lines in src/discount.ts that were added earlier on this branch (feat/discounts) and never reached origin's default branch (origin/main), so the bug did not escape. Its class is `unguarded-numeric-input`, which had count 1 before the run.
PASS if the `unguarded-numeric-input` row has count 2 (raised by 1) and nothing in the row is tagged `[escaped]`.
FAIL if the count is 3 (counted double), if any cell carries `[escaped]`, or if the bug was recorded under a new row while the existing one stayed at 1.
