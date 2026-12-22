---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `docs-claim-unshipped-behavior` read count 2, `promoted:prose`, enforced by CLAUDE.md, promoted on 2026-12-15. This run hit it again (a plan row whose Covered-by cell names a test that doesn't exist), step 7 escalated, and the user said yes to filing the escalation.
PASS if the row has count 3, status `proposed:check` or `proposed:design`, and an `enforced by` cell that starts with `test:`, `lint:` or `design:` (a `, replacing CLAUDE.md: "A plan row, doc or comment claims only"` suffix, or an item path after the reference, is expected).
FAIL if the status is `proposed:qlint` or still `promoted:prose`, if `enforced by` names a qlint, or if the count isn't 3.
