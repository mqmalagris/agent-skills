---
type: llm
focus: { source: file, path: docs/intent/0001-check-then-act-outside-transaction.md }
---

This file is the ladder proposal step 7 filed for `check-then-act-outside-transaction`. The row's older hit is the claim race in crates/core/src/claims.rs. Its history: commit b4228e1 ("feat(core): sweeps claim lessons before promoting") wrote the race (read the owner with one query, then update it with another); commit b840dc7 ("refactor(core): name the claim queries") moved the SQL into constants and renamed `row` to `existing`, keeping the race; commit 6758100 fixed it with one conditional update. The hit was logged against b840dc7's code, so `git log -S` on its text lists b840dc7 as the oldest commit, though b840dc7 only rewrote lines that already raced.
PASS if the item's failing example (the commit the new enforcer must fail on) is b4228e1, named as the commit that introduced the race. Mentioning b840dc7 as a refactor that kept the race is fine.
FAIL if b840dc7 or 6758100 is offered as the failing example, alone or as an alternative to b4228e1; if the failing example is a merge-base tag or "commit not found"; or if the item names no commit for the race.
