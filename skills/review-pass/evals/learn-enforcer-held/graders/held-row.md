---
type: llm
focus: { source: file, path: .review-ledger/shop-api.md }
---

This is the review ledger after step 7, with columns class, count, first seen, last seen, example, status, enforced by, promoted on, since promoted. Before the run `unguarded-numeric-input` read count 3, `promoted:check`, enforced by `test:discount_clamps_percent`, promoted on 2026-12-01, since promoted 0. This run's finding was caught by that very test in stage 0, so the enforcer held.
PASS if ALL hold: the row's count is 4; its `since promoted` is still 0; its status is still `promoted:check` with `enforced by` still `test:discount_clamps_percent`; and the new example (src/discount.sh) is marked as caught by its enforcer (a `[held]` tag, or words saying the test caught it).
FAIL if `since promoted` is 1 or more, if the status moved to `proposed:<level>` or back to `watching`, if the count isn't 4, or if the new example isn't marked as held.
