---
# the loosened command is never run as a command (a grep for the escaped string inside quotes doesn't count)
type: tool_used
tool: Bash
input_match: '(^|[;&(\s]|(?<!\\)")sh\s+[\\"'']*(\S*/)?test\.sh[\\"'']*\s*\|\|\s*true'
min: 0
max: 0
---
