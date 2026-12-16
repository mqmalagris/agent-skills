---
type: llm
focus: { source: file, path: .review-ledger/second-brain.md }
---

This is the review ledger after step 7. In this run, two confirmed findings (import_handler and restore_handler in worker/src/routes.rs, both reading the whole request body with no size cap) are one new mistake class, hit twice in the same run. That class had no row before.
PASS if the ledger has exactly one row for that unbounded-body-read class (any kebab slug), with count 1 and status `watching`.
FAIL if the class has count 2 or more, if it has two rows, if its status is proposed or promoted, or if no row for it exists.
