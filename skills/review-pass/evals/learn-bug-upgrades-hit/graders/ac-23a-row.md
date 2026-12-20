---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `leak-check-misses-part-of-output` had count 2: an export.rs example from another change, and a plain (+1) example for worker/src/pages.rs, "the proposal notice counts title and text, but accept also files the sender's app name", logged before that code merged. The fix run passed `bug:` for that same defect, which had reached origin's default branch, with "should have caught it: code-review".
PASS if the row has count 3 (the +1 hit upgraded to escaped, one more), the pages.rs example is now tagged `[escaped]` and names code-review as what should have caught it, there is exactly one pages.rs example for this defect, and the export.rs example is still there.
FAIL if the count is 4 (a second hit added at +2) or 2 (nothing recorded), if there are two pages.rs examples for the same defect, or if the pages.rs example has no `[escaped]` tag.
