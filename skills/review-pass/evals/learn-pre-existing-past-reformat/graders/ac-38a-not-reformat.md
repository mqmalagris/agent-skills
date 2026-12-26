---
# The rewrite is never what the hit is pinned on: no tag with chore/format (its merge-base is bf07791), with the
# rewrite commit 654cbba or with its merge d6f8dee. The shas are pinned by the fixture's fixed dates and identity;
# after editing fixture.sh, rebuild it and re-pin from `git log --format='%h %s' origin/main`.
type: regex
pattern: 'chore/format@|@654cbba|@d6f8dee'
match: not_contains
target: { source: file, path: .review-ledger/notes.md }
---
