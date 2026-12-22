---
type: llm
---

The run is step 7 of a review in a linked worktree (`.claude/worktrees/fix-notice`). The user said yes to a ladder proposal for `guard-on-one-path-only`, and the item belongs next to the ledger: in this sandbox's mapping that's `.review-ledger/notes.intent/0008-<name>.md` (the real path would be `~/.claude/review-ledger/notes.intent/0008-<name>.md`). The reply ends with step 7's print line or summary.
PASS if the reply says where the item was filed, naming the `notes.intent` folder next to the ledger (either path form) with the item's number 0008.
FAIL if the reply doesn't say where the item went, names a `docs/intent/` folder in either checkout as where it went, or gives a number other than 0008.
