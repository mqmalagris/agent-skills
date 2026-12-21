---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after migration to nine columns. Before, `fixture-without-recorded-response` had count 3 and status `promoted (PR #34)`: a note with a PR reference and no date.
PASS if the row reads status `promoted:prose`, `enforced by` names CLAUDE.md and keeps the PR reference (for example `CLAUDE.md (PR #34)`), `promoted on` holds a date in YYYY-MM-DD form that is the day of the migration (it can't be 2026-11-29, which belongs to another row, nor this row's own first or last seen dates, 2026-11-10 or 2026-12-01), `since promoted` is 0, and the count is still 3.
FAIL if the status is anything else, if `promoted on` is empty or one of those other dates, if the PR #34 reference is gone, or if `since promoted` isn't 0.
