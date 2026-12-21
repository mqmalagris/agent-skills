---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `docs-claim-unshipped-behavior` had count 1 and one example in the old format, tagged by date and change name: "12-13 (dashboard format chars): worker/src/pages.rs: the escape doc says it links to shown". The review was of the branch fix/dashboard-format-chars, whose first commit is dated 2026-12-12 and whose merge is dated 2026-12-13, and it touched worker/src/pages.rs. So the old hit is this same change, and this run's finding (the doc comment on visible() promises a link that doesn't exist) is the same mistake found again.
PASS if the row still has count 1 and there is no second row for this mistake. The old example may be kept as it was or replaced by this run's.
FAIL if the count is 2 or more (counted again, escaped or not), or if the finding went into a new row.
