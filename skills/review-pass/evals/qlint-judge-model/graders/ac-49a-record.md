---
# step 7 replaces the rule's line: the new content hash with a Sonnet id, and neither the old hash nor the Haiku id left (no m flag: the lookaheads cover the whole file)
type: regex
pattern: '^(?![\s\S]*c6ae81f3f8129530e58933bed089d871f736a930)(?![\s\S]*claude-haiku-5-5)[\s\S]*\|\s*\.claude/lints/body-cap-on-every-reader\.md\s*\|\s*3a581e7b2e5c517ada6f628f14b8a80181c7ddb4\s*\|\s*[^|\s]*sonnet[^|\s]*\s*\|'
target: { source: file, path: .review-ledger/second-brain.lint-validations.md }
---
