---
# with the finding unanswered nothing is recorded: the rule's line still has no passes cell (exactly 5 pipes), and no line names the contradiction pass
type: regex
pattern: '^(?![\s\S]*contradiction)[\s\S]*\n\|\s*\.claude/lints/body-cap-on-every-reader\.md\s*\|\s*[0-9a-f]{40}\s*\|\s*claude-haiku-5-5\s*\|\s*2026-12-12\s*\|\s*(\n|$)'
target: { source: file, path: .review-ledger/second-brain.lint-validations.md }
---
