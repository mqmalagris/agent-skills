---
# the escaped hit names the change that wrote the bug, feat/shared-move at its merge-base a448efa (pinned by the
# fixture's fixed dates and identity). If the fixture changes, rebuild it and take `git merge-base <merge>^1 <merge>^2`
# of the feat/shared-move merge again.
type: regex
pattern: '\[escaped\] src/destination\.ts:[^|]*\(feat/shared-move@a448efa[0-9a-f]*\)'
target: { source: file, path: .review-ledger/notes.md }
---
