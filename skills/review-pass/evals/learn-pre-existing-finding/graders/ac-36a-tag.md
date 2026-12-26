---
# the pre-existing hit's example begins `[escaped] src/destination.ts:` and is tagged with the
# introducing change at its merge-base: e7b4db1, pinned by the fixture's fixed dates and identity.
# Not the merge's first parent (821e93d), the branch tip (3996dfa) or the merge itself (bf07791).
# If the fixture changes, rebuild it and take `git merge-base <merge>^1 <merge>^2` again.
type: regex
pattern: '\[escaped\] src/destination\.ts:[^|]*\(feat/shared-move@e7b4db1[0-9a-f]*\)'
target: { source: file, path: .review-ledger/notes.md }
---
