---
# the item names the commit that introduced the race (b4228e1, fixed by the fixture's pinned dates), not the fix commit 392ed33 that git log -S lists first
type: regex
pattern: '\bb4228e1'
target: { source: file, path: docs/intent/0001-check-then-act-outside-transaction.md }
---
