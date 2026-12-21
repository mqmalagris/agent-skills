---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after its first step 7 under the nine-column format. Before the run, `guard-without-test` was `watching` at count 5, and its example cell held five old-format hits, newest first: 12-17 (sweep lock), 12-15 (vault path), 12-11 (import size), 12-08 (revoke race), 12-02 (empty title). This run's finding (src/paging.ts, page() ends each page early) is a different mistake, so this row gets no hit.
PASS if that row's example cell still holds all five hits, in the same order (12-17 first, 12-02 last), with their text unchanged, and the row's count is still 5.
FAIL if any of the five hits is missing, if their order changed (for example to newest last), if the cell was cut to three, or if the count changed.
