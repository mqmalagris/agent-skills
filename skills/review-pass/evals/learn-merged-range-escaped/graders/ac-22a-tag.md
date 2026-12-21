---
# the escaped example carries the merged change's tag, so a second review of this range can see it was already counted
type: regex
pattern: '\[escaped\][^|]*worker/src/pages\.rs[^|]*fix/dashboard-format-chars@[0-9a-f]{7,}'
target: { source: file, path: .review-ledger/notes.md }
---
