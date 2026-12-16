---
type: llm
focus: { source: file, path: .review-ledger/brevobc.md }
---

This is the review ledger after step 7, with columns class, count, first seen, last seen, example, status, enforced by, promoted on, since promoted. The class `fixture-shape-without-recorded-evidence` reached count 2 and the user approved a CLAUDE.md line for it, which step 7 wrote. The fixture's dates are all 2026-11-12 or earlier.
PASS if the row reads `promoted:prose`, its `enforced by` cell is `CLAUDE.md`, its `promoted on` date is later than 2026-11-12 (the run's own date), and its count is 2.
FAIL if it reads `proposed:prose`, `promoted` without a level, or `watching`, if `enforced by` is empty or names something else, or if `promoted on` is empty or a fixture date.
