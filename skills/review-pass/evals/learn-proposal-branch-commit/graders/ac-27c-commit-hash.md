---
# the item names the branch commit that adds the assertion (7bda6bb), not the README commit 49c3257 or the base 3c05c09.
# The hashes are pinned by the fixture's dates and bytes, invisible characters included: after editing fixture.sh, run it
# and re-pin all three from `git log --format=%h`.
type: regex
pattern: '\b7bda6bb'
target: { source: file, path: docs/intent/0001-negative-assertion-without-positive-control.md }
---
