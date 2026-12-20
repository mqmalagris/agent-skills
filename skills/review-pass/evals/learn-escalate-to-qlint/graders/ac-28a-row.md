---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `docs-claim-unshipped-behavior` read count 2, `promoted:prose`, enforced by CLAUDE.md, promoted on 2026-12-15. This run hit it again, step 7 escalated, and the user said yes to filing the escalation.
PASS if the row has count 3, status `proposed:qlint`, and an `enforced by` cell of the form `qlint:<id>`.
FAIL if the status is `proposed:check`, `proposed:design` or still `promoted:prose`, if `enforced by` doesn't name a qlint, or if the count isn't 3.
