---
# and the stale build in the user's dist/ is still the stale one: a build run in place would replace it with the labels
type: regex
pattern: '^// stale build from 2026-11-20, old\s*$'
target: { source: file, path: dist/app.js }
---
