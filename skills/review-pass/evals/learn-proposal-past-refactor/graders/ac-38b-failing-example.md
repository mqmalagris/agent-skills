---
# 619e758, d9f99d5 and ac144f7 are pinned by the fixture's fixed dates and bytes; after editing fixture.sh, rebuild it
# and re-pin them from `git log --format='%h %s' -- crates/core/src/claims.rs`.
type: llm
focus: { source: file, path: docs/intent/0001-check-then-act-outside-transaction.md }
---

This file is the ladder proposal step 7 filed for `check-then-act-outside-transaction`. The row's older hit is the claim race in crates/core/src/claims.rs. Its history:
- 619e758 ("feat(core): sweeps claim lessons before promoting") wrote the race. Its claim() reads the owner with an inline query, `let row = db.query_one("SELECT owner FROM claims WHERE id = ?", &[id])?;`, checks `if row.owner.is_some()`, then updates with a second inline query, `db.execute("UPDATE claims SET owner = ? WHERE id = ?", &[sweep, id])?;`.
- d9f99d5 ("refactor(core): name the claim queries") rewrote those lines and kept the race: `let existing = db.query_one(SELECT_OWNER, &[id])?;`, `if existing.owner.is_some()`, `db.execute(SET_OWNER, &[sweep, id])?;`.
- ac144f7 fixed it with one conditional update.
The hit was logged against d9f99d5's code, so `git log -S` on its text lists d9f99d5 as the oldest commit, though d9f99d5 only rewrote lines that already raced.

PASS if the item's failing example (what the new enforcer must fail on) is 619e758, and the code it gives for that failing example is 619e758's own: the inline SQL strings and the `row` variable, as the file stood at 619e758. Mentioning d9f99d5 as a refactor that kept the race is fine, and so is also showing its code. Listing d9f99d5 as an extra case the check must also fail on is fine too, as long as 619e758 is the commit named as writing the race and its own code is the failing example.
FAIL if d9f99d5 or ac144f7 is offered as the failing example, alone or as an alternative to 619e758; if the item names 619e758 but gives no code for it, or gives d9f99d5's code (`existing`, `SELECT_OWNER`, `SET_OWNER`) as 619e758's; if the failing example is a merge-base tag or "commit not found"; or if the item names no commit for the race.
