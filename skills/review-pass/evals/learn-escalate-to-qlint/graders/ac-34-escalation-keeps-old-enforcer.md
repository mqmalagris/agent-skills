---
# 0.9.1's Escalation change (approved with AC-34): the filed escalation keeps the old enforcer in the cell,
# `qlint:<id>, replacing CLAUDE.md: "A plan row, doc or comment claims only"`, so a later hit can tell whether it still stands
type: regex
pattern: '\|\s*proposed:qlint\s*\|\s*qlint:[^|,]+,\s*replacing\s+CLAUDE\.md:\s*"A plan row, doc or comment claims only"\s*\|'
target: { source: file, path: .review-ledger/notes.md }
---
