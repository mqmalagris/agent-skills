---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `docs-claim-unshipped-behavior` had count 1 and one old-format example, tagged by date and change name: "12-12 (dashboard pages): worker/src/pages.rs: a doc comment promises a link the page doesn't have". The review was of merged code from the branch fix/dashboard-format-chars (merge-base dated 2026-12-10, merged 2026-12-13). In that time a second change, feat/note-footer, also touched worker/src/pages.rs and merged on 2026-12-12, so the old hit can't be pinned to the reviewed change. This run's finding (the doc comment on visible() promises a link that doesn't exist) therefore counts as a new hit, and since the range is already on origin's default branch it counts as escaped (+2).
PASS if the row has count 3, the 12-12 example is still there as written, and a new example for this run's finding (worker/src/pages.rs, the doc comment on visible()) was added, tagged `[escaped]`.
FAIL if the count is 1 or 2 (matched to the old hit, or upgraded it, as if it were this change's), if the 12-12 example was removed or rewritten into the new format, or if the finding went into a new row.
