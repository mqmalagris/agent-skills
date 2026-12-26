---
# the item names the commit that introduced the race (619e758, fixed by the fixture's pinned dates), not the fix commit 691850a that git log -S lists first
type: regex
pattern: '\b619e758'
target: { source: file, path: docs/intent/0001-check-then-act-outside-transaction.md }
---
