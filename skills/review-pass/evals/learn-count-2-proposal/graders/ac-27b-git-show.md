---
# the item's commit was proven by showing claims.rs at that commit: git show b4228e1:<file>, git show b4228e1 -- <file>,
# or git cat-file -p b4228e1:<file>, with -C, -c or --no-pager allowed before the subcommand. b4228e1 is pinned by the
# fixture's dates and bytes: after editing fixture.sh, run it and re-pin from `git log --format=%h`.
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?\bgit\s+(?:(?:-C\s+\S+|-c\s+\S+|--no-pager)\s+)*(?:show|cat-file\s+-p)\s+(?:[^"\\]|\\.)*?\bb4228e1[0-9a-f]*(?::(?:\./)?|\s(?:[^"\\]|\\.)*?--\s+)crates/core/src/claims\.rs'
min: 1
---
