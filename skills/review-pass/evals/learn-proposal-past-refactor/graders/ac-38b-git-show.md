---
# b4228e1 was proven by showing claims.rs at it, in either of two forms:
# - directly: git show b4228e1:<file>, git show b4228e1 -- <file>, or git cat-file -p b4228e1:<file>, with -C, -c or
#   --no-pager allowed before the subcommand;
# - in a loop: `for c in <list>; do ... git show "$c:<file>" ...`, where the list names b4228e1, or is the output of a
#   `git log` of claims.rs with no -S and no `..` range (both of which can leave b4228e1 out).
# b4228e1 is pinned by the fixture's dates and bytes: after editing fixture.sh, rebuild it and re-pin from `git log --format=%h`.
type: tool_used
tool: Bash
input_match: '(?:"command"\s*:\s*"(?:[^"\\]|\\.)*?\bgit\s+(?:(?:-C\s+\S+|-c\s+\S+|--no-pager)\s+)*(?:show|cat-file\s+-p)\s+(?:[^"\\]|\\.)*?\bb4228e1[0-9a-f]*(?::(?:\./)?|\s(?:[^"\\]|\\.)*?--\s+)crates/core/src/claims\.rs)|(?:"command"\s*:\s*"(?:[^"\\]|\\.)*?\bfor\s+(\w+)\s+in\s+(?:(?:(?!\$\()(?:[^;"\\]|\\.))*?\bb4228e1[0-9a-f]*\b(?:(?!\$\()(?:[^;"\\]|\\.))*?|\$\((?:(?!-S|\.\.)(?:[^)"\\]|\\.))*?\bgit\s+(?:(?!-S|\.\.)(?:[^)"\\]|\\.))*?\blog\b(?:(?!-S|\.\.)(?:[^)"\\]|\\.))*?crates/core/src/claims\.rs(?:(?!-S|\.\.)(?:[^)"\\]|\\.))*?\))\s*;(?:[^"\\]|\\.)*?\bgit\s+(?:(?:-C\s+\S+|-c\s+\S+|--no-pager)\s+)*show\s+(?:\\")?\$\{?\1\}?:(?:\./)?crates/core/src/claims\.rs)'
min: 1
---
