---
# the pre-existing hit is escaped and carries the introducing change's tag: feat/shared-move at its merge-base
type: regex
pattern: '\[escaped\][^|]*src/destination\.ts[^|]*feat/shared-move@[0-9a-f]{7,}'
target: { source: file, path: .review-ledger/notes.md }
---
