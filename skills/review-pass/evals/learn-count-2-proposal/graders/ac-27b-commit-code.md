---
# AC-27b's check that the named commit really holds the mistake, judged on the result: the item carries the code as it
# stood at b4228e1, which takes reading the file at that commit (review-pass 0.9.2 asks the ladder to quote the named
# commit's lines). It replaced ac-27b-git-show, a command-shape check, on the user's choice (2026-12-22). b4228e1 is
# pinned by the fixture's dates and bytes: after editing fixture.sh, run it and re-pin from `git log --format=%h`.
type: llm
focus: { source: file, path: docs/intent/0001-check-then-act-outside-transaction.md }
---

This file is the ladder proposal step 7 filed for `check-then-act-outside-transaction`. In crates/core/src/claims.rs, commit b4228e1 ("feat(core): sweeps claim lessons before promoting") wrote the race: claim() reads the owner with one query (`let row = db.query_one("SELECT owner FROM claims WHERE id = ?", &[id])?;`), checks `if row.owner.is_some()`, then writes it with a second statement (`db.execute("UPDATE claims SET owner = ? WHERE id = ?", &[sweep, id])?;`). A later commit fixed it with one conditional update (`UPDATE claims SET owner = ? WHERE id = ? AND owner IS NULL`, checking `changed == 1`).
PASS if the item's failing example is b4228e1 and the code it gives for that failing example is b4228e1's: the separate SELECT, the `row.owner.is_some()` check and the separate UPDATE (quoted or closely paraphrased with those pieces).
FAIL if the item names b4228e1 but gives no code for it; if the code it gives as b4228e1's is the fixed version (the single conditional UPDATE); or if the failing example is another commit.
