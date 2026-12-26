---
# the item names the branch commit that adds the assertion (733dc43), not the README commit db9a50f or the base faf0bca.
# The hashes are pinned by the fixture's dates and bytes, invisible characters included: after editing fixture.sh, run it
# and re-pin all three from `git log --format=%h`.
type: regex
pattern: '\b733dc43'
target: { source: file, path: docs/intent/0001-negative-assertion-without-positive-control.md }
---
