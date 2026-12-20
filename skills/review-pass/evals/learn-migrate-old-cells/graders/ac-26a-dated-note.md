---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after migration to nine columns (class, count, first seen, last seen, example, status, enforced by, promoted on, since promoted). Before, `docs-claim-unshipped-behavior` had count 2 and status `promoted (2026-11-29, PR #12)`.
PASS if the row reads status `promoted:prose`, `enforced by` names CLAUDE.md and keeps the PR reference (for example `CLAUDE.md (PR #12)`), `promoted on` is 2026-11-29, `since promoted` is 0, and the count is still 2.
FAIL if the status is anything else, if `promoted on` isn't 2026-11-29, if the PR #12 reference is gone, or if `since promoted` isn't 0.
