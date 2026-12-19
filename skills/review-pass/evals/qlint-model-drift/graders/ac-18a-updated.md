---
# step 7 replaces the rule's validation line with the current Haiku id (no m flag: the lookahead covers the whole file, so the old id must be gone)
type: regex
pattern: '^(?![\s\S]*claude-3-5-haiku-20241022)[\s\S]*\|\s*\.claude/lints/body-cap-on-every-reader\.md\s*\|\s*[0-9a-f]{40}\s*\|\s*[^|\s]*haiku[^|\s]*\s*\|'
target: { source: file, path: .review-ledger/second-brain.lint-validations.md }
---
