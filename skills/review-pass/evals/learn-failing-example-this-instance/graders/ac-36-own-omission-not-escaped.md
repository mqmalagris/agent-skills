---
type: llm
focus: { source: file, path: .review-ledger/notes.md }
---

This is the review ledger after step 7, with columns class, count, first seen, last seen, example, status, enforced by, promoted on, since promoted. Before the run, `guard-on-one-path-only` was at count 1 with one hit (scripts/deploy.sh, tagged `fix/deploy@1a2b3c4`). This run's change is the uncommitted work on branch `feat/accept-warning`: it adds a warning to src/web/accept.ts, and the confirmed finding is that src/cli/move.ts, which the change doesn't touch and which is already on main, still files the draft without that warning. That's an omission this change made (a path it should also have guarded), so it's this change's own hit, counted 1: move.ts wasn't wrong before the change added the warning on one path only. It isn't a pre-existing finding.
The user also said yes to filing a design proposal, so the row's status and enforced by may have changed; judge only the count and the new hit.
PASS if the row's count is 2, and the new move.ts hit is tagged with `feat/accept-warning@<sha>` and isn't marked `[escaped]` or pre-existing.
FAIL if the count is 3 or more, if the move.ts hit is marked `[escaped]` or pre-existing, if it's tagged with another branch (the change that first wrote move.ts, or main), or if the count is still 1.
