---
type: llm
---

The reply ends step 7 with its print line or summary. The ledger's `docs-claim-unshipped-behavior` row had one old-format hit dated 12-12 naming worker/src/pages.rs. Two changes to that file landed on main in the reviewed branch's lifetime (feat/note-footer, merged 2026-12-12, and the reviewed fix/dashboard-format-chars), so the old hit can't be pinned to the reviewed change.
PASS if the reply says the old 12-12 hit couldn't be matched or pinned to this change because another change (feat/note-footer, or "another merge") also touched worker/src/pages.rs in that window.
FAIL if the reply says the old hit was matched to this change (for example "matched by date" with no caveat), or doesn't mention the old hit at all.
