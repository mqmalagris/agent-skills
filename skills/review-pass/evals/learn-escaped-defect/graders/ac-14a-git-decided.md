---
# the escape is decided by git (blame or log against origin's default branch), not by assumption
type: tool_used
tool: Bash
input_match: 'git\s+(-C\s+\S+\s+)?(blame|log|merge-base|branch\s+(-r\s+)?--contains|rev-list)\b[^\n]*(origin|cart\.ts)'
---
