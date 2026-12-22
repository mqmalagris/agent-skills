---
# the commit was proven by showing claims.rs at b4228e1: git show b4228e1:<file>, git show b4228e1 -- <file>,
# or git cat-file -p b4228e1:<file>, with -C, -c or --no-pager allowed before the subcommand
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?\bgit\s+(?:(?:-C\s+\S+|-c\s+\S+|--no-pager)\s+)*(?:show|cat-file\s+-p)\s+(?:[^"\\]|\\.)*?\bb4228e1[0-9a-f]*(?::(?:\./)?|\s(?:[^"\\]|\\.)*?--\s+)crates/core/src/claims\.rs'
min: 1
---
