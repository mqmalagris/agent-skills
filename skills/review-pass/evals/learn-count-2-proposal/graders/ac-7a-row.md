---
type: llm
focus: { source: file, path: .review-ledger/second-brain.md }
---

This is the review ledger after step 7. Its columns are class, count, first seen, last seen, example, status, enforced by, promoted on, since promoted. Step 7 proposed a ladder level for `check-then-act-outside-transaction` and filed a follow-up item, but the enforcer doesn't exist in the repo yet.
PASS if the `check-then-act-outside-transaction` row has count 2, a status of the form `proposed:<level>` where level is design, check, qlint or prose, and an `enforced by` cell naming the planned enforcer.
FAIL if the row's status is `watching`, `promoted` or `promoted:<level>`, if the count isn't 2, or if the `enforced by` cell is empty.
