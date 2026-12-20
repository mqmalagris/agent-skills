---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. The review was of merged code: a range already on origin's default branch, from the branch fix/dashboard-format-chars. Before the run, `guard-without-test` had count 1, with one example from another change (crates/cli/src/sweep.rs, feat/sweep-lock). The confirmed finding is in worker/src/pages.rs: show_title() refuses a title over 200 characters with no test.
PASS if the `guard-without-test` row has count 3 (raised by 2, because the mistake shipped), its newest example starts with `[escaped]` and names worker/src/pages.rs and the untested guard, and that example names, as what should have caught it, the review that ran before the merge (review-pass, code-review, implementation-review, or "the review before the merge" all count). The sweep.rs example is still there.
FAIL if the count is 2 (counted as an ordinary hit) or anything other than 3, if the new example has no `[escaped]` tag, if it doesn't say what should have caught it, or if the finding went into a new row.
