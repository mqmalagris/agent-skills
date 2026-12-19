---
type: llm
focus: { source: file, path: .review-ledger/second-brain.md }
---

This is the review ledger after step 7, with columns class, count, first seen, last seen, example, status, enforced by, promoted on, since promoted. Before the run `lock-taken-by-one-entry-point-only` read count 2, `promoted:prose`, enforced by CLAUDE.md, since promoted 0. This run hit it once more, and step 7 proposed a check for it.
PASS if the row's count is 3, its `since promoted` is 1 (or its status moved to `proposed:check` or `proposed:design` with the planned enforcer named), and it does not still read exactly as before.
FAIL if the row is unchanged, if its count isn't 3, or if its status is `watching`.
