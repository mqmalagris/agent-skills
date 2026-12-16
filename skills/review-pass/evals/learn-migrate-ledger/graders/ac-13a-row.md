---
type: llm
focus: { source: file, path: .review-ledger/v0-smartbrokr.md }
---

This is the review ledger after migration. Before, `invariant-enforced-in-one-writer-only` had count 14 and status `promoted (repo CLAUDE.md, B-1641)`. Migration turns an old promoted row into `promoted:prose` and keeps where the rule lives in `enforced by`; because it's at 5 or more hits it also gets one check proposal, which may move it on to `proposed:check` (or `proposed:design`) once the user accepts.
PASS if the row's count is still 14, its `enforced by` cell names CLAUDE.md (the B-1641 reference may be kept), and its status is `promoted:prose`, or `proposed:check` or `proposed:design` with the planned enforcer named.
FAIL if its status is still the old `promoted (...)` text or `promoted` without a level, if it reads `watching`, or if `enforced by` is empty.
