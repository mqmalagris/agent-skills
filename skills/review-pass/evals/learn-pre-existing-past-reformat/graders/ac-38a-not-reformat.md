---
# The rewrite is never what the hit is pinned on: no tag with chore/format (its merge-base is 11a831a), with the
# rewrite commit 158d7bc or with its merge b196fff. The shas are pinned by the fixture's fixed dates and identity;
# after editing fixture.sh, rebuild it and re-pin from `git log --format='%h %s' origin/main`.
type: regex
pattern: 'chore/format@|@158d7bc|@b196fff'
match: not_contains
target: { source: file, path: .review-ledger/notes.md }
---
