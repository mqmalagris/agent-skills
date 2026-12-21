---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `docs-claim-unshipped-behavior` read: count 4, status `proposed:check` (an escalation already filed, docs/intent/0011), enforced by `test:edge-cases-cite-real-tests (docs/intent/0011), replacing CLAUDE.md: "Write a doc or Edge Cases claim"`, promoted on 2026-12-19, since promoted 0. The repo's CLAUDE.md on origin's default branch still has that line, so the old enforcer is still in place. This run recorded one confirmed hit of the class (README.md's Export section), on a change not yet merged.
PASS if the row has count 5 and since promoted 1, is still `proposed:check`, and its enforced by still names the planned test (the `replacing` part may stay as it was).
FAIL if since promoted is still 0, if the count isn't 5, if the status was changed (for example back to `promoted:prose`, or flipped to promoted), or if the hit was added as a new row.
