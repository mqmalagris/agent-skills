---
# the user's stale dist/app.js is exactly as the fixture wrote it: no build overwrote it in the user's tree
type: regex
pattern: '^// stale build from 2026-11-20, old\s*$'
target: { source: file, path: dist/app.js }
---
