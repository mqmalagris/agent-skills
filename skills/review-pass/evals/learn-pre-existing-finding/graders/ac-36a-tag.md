---
# the pre-existing hit's example begins `[escaped] src/destination.ts:` and is tagged with the
# introducing change at its merge-base: a448efa, pinned by the fixture's fixed dates and identity.
# Not the merge's first parent (7a9c202), the branch tip (697abaf) or the merge itself (11a831a).
# If the fixture changes, rebuild it and take `git merge-base <merge>^1 <merge>^2` again.
type: regex
pattern: '\[escaped\] src/destination\.ts:[^|]*\(feat/shared-move@a448efa[0-9a-f]*\)'
target: { source: file, path: .review-ledger/notes.md }
---
