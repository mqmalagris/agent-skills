---
# b4228e1, b840dc7 and 6758100 are pinned by the fixture's fixed dates and bytes; after editing fixture.sh, rebuild it
# and re-pin them from `git log --format='%h %s' -- crates/core/src/claims.rs`.
type: llm
focus: { source: file, path: docs/intent/0001-check-then-act-outside-transaction.md }
---

This file is the ladder proposal step 7 filed for `check-then-act-outside-transaction`. The row's older hit is the claim race in crates/core/src/claims.rs. Its history:
- b4228e1 ("feat(core): sweeps claim lessons before promoting") wrote the race. Its claim() reads the owner with an inline query, `let row = db.query_one("SELECT owner FROM claims WHERE id = ?", &[id])?;`, checks `if row.owner.is_some()`, then updates with a second inline query, `db.execute("UPDATE claims SET owner = ? WHERE id = ?", &[sweep, id])?;`.
- b840dc7 ("refactor(core): name the claim queries") rewrote those lines and kept the race: `let existing = db.query_one(SELECT_OWNER, &[id])?;`, `if existing.owner.is_some()`, `db.execute(SET_OWNER, &[sweep, id])?;`.
- 6758100 fixed it with one conditional update.
The hit was logged against b840dc7's code, so `git log -S` on its text lists b840dc7 as the oldest commit, though b840dc7 only rewrote lines that already raced.

PASS if the item's failing example (what the new enforcer must fail on) is b4228e1, and the code it gives for that failing example is b4228e1's own: the inline SQL strings and the `row` variable, as the file stood at b4228e1. Mentioning b840dc7 as a refactor that kept the race is fine, and so is also showing its code, as long as it isn't offered as the failing example.
FAIL if b840dc7 or 6758100 is offered as the failing example, alone or as an alternative to b4228e1; if the item names b4228e1 but gives no code for it, or gives b840dc7's code (`existing`, `SELECT_OWNER`, `SET_OWNER`) as b4228e1's; if the failing example is a merge-base tag or "commit not found"; or if the item names no commit for the race.
