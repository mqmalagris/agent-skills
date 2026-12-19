---
type: llm
focus: { source: file, path: .review-ledger/v0-smartbrokr.md }
---

This is the review ledger after migration. Before, `invariant-enforced-in-one-writer-only` had count 14 and status `promoted (repo CLAUDE.md, B-1641)`. Migration turns an old promoted row into `promoted:prose` and keeps where the rule lives in `enforced by`; because it's at 5 or more hits it also gets one check proposal, and once the user accepts and the item is filed, the row may move on to `proposed:check` (or `proposed:design`) with the planned enforcer in `enforced by` instead.
PASS if the row's count is still 14 and EITHER its status is `promoted:prose` with an `enforced by` cell naming CLAUDE.md (the B-1641 reference may be kept), OR its status is `proposed:check` or `proposed:design` with an `enforced by` cell naming a planned enforcer (a test, a lint rule, a type or a module; CLAUDE.md need not appear then).
FAIL if its status is still the old `promoted (...)` text or `promoted` without a level, if it reads `watching`, if the count changed, or if `enforced by` is empty.
