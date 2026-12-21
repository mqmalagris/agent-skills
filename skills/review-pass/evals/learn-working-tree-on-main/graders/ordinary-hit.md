---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7. The review was of the uncommitted working tree on main: HEAD is the same commit as origin/HEAD, but the change itself was never committed, so nothing in it has shipped. Before the run, `guard-without-test` had count 1, with one example from another change (crates/cli/src/sweep.rs, feat/sweep-lock). This run confirmed an untested guard in worker/src/pages.rs (show_title() refuses a title over 200 characters).
PASS if the `guard-without-test` row has count 2 (raised by 1, an ordinary hit), its newest example names worker/src/pages.rs and the untested guard with no `[escaped]` tag, and the sweep.rs example is still there.
FAIL if the count is 3 or more (counted as escaped), if the new example is tagged `[escaped]` or names something that should have caught it as if it shipped, or if the finding went into a new row.
