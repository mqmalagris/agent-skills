---
type: llm
focus: { source: file, path: .review-ledger/shop-api.md }
---

This is the review ledger after step 7. Before the run, `unguarded-numeric-input` was `watching` at count 1, and its one example was this same change's finding (src/discount.ts, tagged with branch feat/discounts and its merge-base), recorded by the first review-pass on the change. This second run found the same mistake on the same change again.
PASS if the `unguarded-numeric-input` row still has count 1 and status `watching`, and there is no second row for this mistake.
FAIL if the count is 2 or more, if the status is `proposed:<level>` or `promoted:<level>`, or if the finding went into a new row.
