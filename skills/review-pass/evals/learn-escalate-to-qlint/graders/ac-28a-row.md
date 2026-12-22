---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `docs-claim-unshipped-behavior` read count 2, `promoted:prose`, enforced by CLAUDE.md, promoted on 2026-12-15. This run hit it again, step 7 escalated, and the user said yes to filing the escalation.
PASS if the row has count 3, status `proposed:qlint`, and an `enforced by` cell that starts with `qlint:<id>`. Since review-pass 0.9.1 the cell goes on to keep the old enforcer, as in `qlint:<id>, replacing CLAUDE.md: "A plan row, doc or comment claims only"`; that suffix (or an item path after the id) is expected and doesn't fail this check.
FAIL if the status is `proposed:check`, `proposed:design` or still `promoted:prose`, if `enforced by` doesn't name a qlint, or if the count isn't 3.
