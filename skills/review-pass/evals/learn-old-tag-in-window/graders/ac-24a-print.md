---
type: llm
---

The reply ends step 7 with its print line or summary. Before the run, the ledger's `docs-claim-unshipped-behavior` row had one old-format hit, tagged "12-13 (dashboard format chars)" rather than with a branch and merge-base. Step 7 should match it to the reviewed change by its date (inside the branch's window, from its merge-base on 2026-12-10 to its merge on 2026-12-13) and file, and say so.
PASS if the reply says the old hit was matched to this change by its date, in those words ("matched by date") or plainly equivalent ones (for example "the 12-13 hit falls inside this branch's dates, so it's the same change").
FAIL if the reply doesn't mention matching the old hit at all, or says it recorded a new, separate hit for this class.
