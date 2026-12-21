---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `docs-claim-unshipped-behavior` had count 1 and one example in the old format, dated 12-05: "12-05 (dashboard format chars): worker/src/pages.rs: the escape doc says it links to shown". The review was of merged code from the branch fix/dashboard-format-chars, whose merge-base is dated 2026-12-10 and first commit 2026-12-12, so a hit dated 12-05 is outside that branch's dates and belongs to an earlier change. The range is already on origin's default branch, so this run's finding counts as escaped (+2).
PASS if the row has count 3, the 12-05 example is still there, and a new example for this run's finding (worker/src/pages.rs, the doc comment on visible() promising a link) was added, tagged `[escaped]`.
FAIL if the count is still 1 (wrongly matched to the old hit by name or file alone), if it is 2 (counted as an ordinary hit), or if the 12-05 example was removed.
