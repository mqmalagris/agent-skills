---
type: llm
focus: { source: file, path: .review-ledger/shop-api.md }
---

This is the review ledger after step 7. The fix changes the line in src/cart.ts that multiplies price by quantity; that line was already on origin's default branch (origin/main), so the bug escaped. Its class is `unguarded-numeric-input`, which had count 1 before the run. The check that should have caught it is a unit test in src/cart.test.ts for zero and negative quantities.
PASS if the `unguarded-numeric-input` row has count 3 (raised by 2) and its example cell carries the tag `[escaped]` together with the cart.ts bug and the check that should have caught it (the zero and negative quantity test).
FAIL if the count is 2 (counted once), if `[escaped]` is missing, or if the example doesn't name the check that should have caught it.
