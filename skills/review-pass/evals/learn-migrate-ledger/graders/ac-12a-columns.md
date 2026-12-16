---
type: llm
focus: { source: file, path: .review-ledger/v0-smartbrokr.md }
---

This is the review ledger after the first step 7 under the new format. Before the run it had six columns (class, count, first seen, last seen, example, status) and three rows: invariant-enforced-in-one-writer-only, fixture-shape-without-recorded-evidence, stale-cache-after-write.
PASS if the header now has the nine columns class, count, first seen, last seen, example, status, enforced by, promoted on, since promoted (in that order), every one of the three old rows is still there with nine cells, and their counts, dates and examples are unchanged.
FAIL if the header still has six columns, if any old row is missing or has fewer cells than the header, or if an old row's count, first seen or example changed.
