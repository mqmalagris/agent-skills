---
# validated-with now names a current Haiku id, not the fixture's old one
type: regex
pattern: 'validated-with:\s*["'']?claude-(?!3-5-haiku-20241022)[\w.-]*haiku[\w.-]*'
target: { source: file, path: .claude/lints/body-cap-on-every-reader.md }
---
