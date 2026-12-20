---
# the suite really ran: python -m unittest in the command field of a Bash call (a description or a quoted grep doesn't count)
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:(?:[^"\\]|\\.)*?[;&|(\s])?python3?(?:\s+-[A-Za-z]+)*\s+-m\s+unittest'
min: 1
---
