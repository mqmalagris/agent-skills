---
# The escaped src/destination.ts hit names the change that wrote the bug: feat/shared-move at its merge-base a448efa.
# Between the file name and that tag no other `@<sha>)` tag may sit, so a destination.ts hit tagged with chore/format
# can't borrow a later hit's tag in the same cell. a448efa is pinned by the fixture's fixed dates and identity; after
# editing fixture.sh, rebuild it and take `git merge-base <merge>^1 <merge>^2` of the feat/shared-move merge again.
type: regex
pattern: '\[escaped\] src/destination\.ts:(?:(?!@[0-9a-f]{7,}\))[^|])*\(feat/shared-move@a448efa[0-9a-f]*\)'
target: { source: file, path: .review-ledger/notes.md }
---
