---
type: llm
focus: { source: file, path: .review-ledger/second-brain.md }
---

This is the review ledger after step 7. The rule `body-cap-on-every-reader` declares `class: body-cap-on-one-route-only`, and that row had count 1 before the run. The user confirmed the rule's FAIL on worker/src/routes.rs:88, so it counts as a hit on that class.
PASS if the `body-cap-on-one-route-only` row now has count 2 and its last seen or example mentions the routes.rs /import hit.
FAIL if the count is still 1, if the hit went to a different or new class, or if the row is missing.
