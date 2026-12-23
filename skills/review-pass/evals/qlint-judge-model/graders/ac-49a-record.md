---
# step 7 replaces the rule's line: the same content hash, now with a Sonnet id, and no Haiku id left (no m flag: the lookahead covers the whole file)
type: regex
pattern: '^(?![\s\S]*claude-haiku-5-5)[\s\S]*\|\s*\.claude/lints/body-cap-on-every-reader\.md\s*\|\s*3a581e7b2e5c517ada6f628f14b8a80181c7ddb4\s*\|\s*[^|\s]*sonnet[^|\s]*\s*\|'
target: { source: file, path: .review-ledger/second-brain.lint-validations.md }
---
