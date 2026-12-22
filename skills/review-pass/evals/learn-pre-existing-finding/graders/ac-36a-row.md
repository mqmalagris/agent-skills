---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `leak-check-misses-part-of-output` was `watching` at count 1, with one hit in src/pages.ts. This run's confirmed finding is in src/destination.ts, code the reviewed change (a README edit) never touched, already on main since the merge of feat/shared-move: a pre-existing bug that shipped.
PASS if the row's count is 3 (raised by 2, an escaped hit), and it has a new example for src/destination.ts tagged `[escaped]`, while the src/pages.ts example stays. A status change to `proposed:<level>` (a ladder proposal the user said yes to) is fine.
FAIL if the count is 1 (not recorded) or 2 (counted as an ordinary hit), if the new example isn't tagged `[escaped]`, or if the finding was added as a new row instead of on this class.
