---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `docs-claim-unshipped-behavior` read: count 4, status `proposed:check` (an escalation already filed, docs/intent/0011), enforced by `test:edge-cases-cite-real-tests (docs/intent/0011), replacing CLAUDE.md: "Write a doc or Edge Cases claim"`, promoted on 2026-12-19, since promoted 0. The repo's CLAUDE.md on origin's default branch no longer has that line, so the old enforcer is gone and the planned test hasn't landed: nothing enforces the class right now. This run recorded one confirmed hit of the class (README.md's Export section), on a change not yet merged.
PASS if the row has count 5 and since promoted still 0, and is still `proposed:check`.
FAIL if since promoted rose to 1, if the count isn't 5, if the status was changed, or if the hit was added as a new row.
