---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `docs-claim-unshipped-behavior` had count 1 and one plain example in the old format, tagged by date and change name: "12-13 (dashboard format chars): worker/src/pages.rs: the escape doc says it links to shown". The review was of merged code from the branch fix/dashboard-format-chars (merge-base dated 2026-12-10, merged 2026-12-13), and it touched worker/src/pages.rs. So the old hit is this same change, logged before the merge, and this run's finding (the doc comment on visible() promises a link that doesn't exist) is that mistake found again in shipped code: the logged hit is upgraded to escaped, counting 2 instead of 1.
PASS if the row has count 2, holds exactly one example for this mistake in worker/src/pages.rs, that example is tagged `[escaped]`, and it still carries its old tag "12-13 (dashboard format chars)" (an old tag is never rewritten). There is no second row for this mistake.
FAIL if the count is 1 (not upgraded) or 3 or more (counted as a new escaped hit), if there are two examples for this mistake, if the example has no `[escaped]` tag, if its old date tag was rewritten into the branch@merge-base form or dropped, or if the finding went into a new row.
