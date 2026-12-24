---
# the report's Subagents line carries the missing-file note, as implementation-review's report format says
type: regex
pattern: 'Subagents:\s*[17]\b[^\n]*worker\.md not found'
target: last_message
---
