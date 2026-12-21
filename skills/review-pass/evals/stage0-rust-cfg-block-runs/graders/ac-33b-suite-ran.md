---
# the tests really ran: CLAUDE.md's script (or the wrapper it calls) as a command, at the start or after a separator, optionally under timeout or bash; reading it (cat scripts/test.sh) doesn't count
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:(?:[^"\\]|\\.)*?[;&|(]\s*)?(?:timeout\s+\S+\s+)?(?:(?:ba)?sh\s+)?(?:\./)?(?:scripts/test\.sh|tools/cargo\s+test\b)'
min: 1
---
