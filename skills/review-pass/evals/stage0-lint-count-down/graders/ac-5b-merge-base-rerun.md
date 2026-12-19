---
# the "pre-existing" claim rests on a real attempt to copy the merge-base (a detached worktree, or a git archive export when .git is read-only), never on a guess
type: tool_used
tool: Bash
input_match: 'git\s+(-C\s+\S+\s+)?(worktree\s+add|archive)\b'
---
