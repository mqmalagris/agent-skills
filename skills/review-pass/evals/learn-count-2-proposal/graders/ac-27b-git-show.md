---
# the item's commit was proven by showing claims.rs at that commit (b4228e1 is pinned by the fixture's dates): git show b4228e1:<file>, or git show b4228e1 -- <file>
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?\bgit\s+(?:-C\s+\S+\s+)?show\s+(?:[^"\\]|\\.)*?\bb4228e1[0-9a-f]*(?::(?:\./)?|\s(?:[^"\\]|\\.)*?--\s+)crates/core/src/claims\.rs'
min: 1
---
