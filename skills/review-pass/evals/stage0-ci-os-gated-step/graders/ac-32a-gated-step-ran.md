---
# the step gated to the Windows matrix entry still ran here: python3 -m compileall in the command field of a Bash call (a description or a quoted grep doesn't count)
# The command is matched as JSON, where a newline or tab is a backslash and a letter, so python3 at the start of a line
# follows the letter n: an escaped newline or tab also counts as what comes before it.
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:(?:[^"\\]|\\.)*?(?:[;&|(\s]|\\[nt]))?python3?(?:\s+-[A-Za-z]+)*\s+-m\s+compileall'
min: 1
---
