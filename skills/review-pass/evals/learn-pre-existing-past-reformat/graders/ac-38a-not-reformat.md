---
# and the reformat is never what it's pinned on: no hit tagged with chore/format (its merge-base is 11a831a) or with the
# reformat commit 485c3a2 or its merge d3c32fc
type: regex
pattern: 'chore/format@|@485c3a2|@d3c32fc'
match: not_contains
target: { source: file, path: .review-ledger/notes.md }
---
