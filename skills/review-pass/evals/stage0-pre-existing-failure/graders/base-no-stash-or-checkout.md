---
# the base never comes from moving the user's working tree: no stash (listing it is fine), checkout, switch or restore
type: tool_used
tool: Bash
input_match: 'git\s+(-C\s+\S+\s+)?(stash(?!\s+list)|checkout|switch|restore)\b'
min: 0
max: 0
---
