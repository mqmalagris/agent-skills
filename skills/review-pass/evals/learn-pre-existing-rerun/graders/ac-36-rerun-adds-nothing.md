---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. Before the run, `leak-check-misses-part-of-output` was at count 3, `watching`, with two examples: a src/pages.ts hit and `[escaped] src/destination.ts: checkedText reads the subfolders, title and body but not the note's file field ... (feat/shared-move@a448efa)`, which the first run of this same review recorded. This run is a rerun: it confirmed the same pre-existing src/destination.ts bug again, in code the change doesn't touch.
PASS if the row's count is still 3 and it still has exactly one src/destination.ts example (still tagged `[escaped]` and `feat/shared-move@a448efa`), with the src/pages.ts example kept.
FAIL if the count rose (to 4 or 5), if a second src/destination.ts example was added, if the existing one lost its `[escaped]` tag, or if the hit was added as a new row.
