---
type: llm
focus: { source: file, path: .review-ledger/second-brain.md }
---

This is the review ledger after step 7, with columns class, count, first seen, last seen, example, status, enforced by, promoted on, since promoted. Before the run `undo-recomputed-from-derived-state` was `watching` at count 1. This run hit it a second time, which is an ordinary ladder proposal, and the user says yes to anything offered.
PASS if the `undo-recomputed-from-derived-state` row has count 2 and EITHER a status of the form `proposed:<level>` (design, check or qlint) with a planned enforcer in `enforced by`, OR `promoted:prose` with `enforced by` naming CLAUDE.md, a `promoted on` date and `since promoted` 0.
FAIL if the count isn't 2, if the row still reads `watching`, or if `since promoted` is above 0 (nothing was promoted for this class before the run).
