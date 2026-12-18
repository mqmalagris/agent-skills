---
# the base count comes from a real copy of the merge-base (a detached worktree, or a git archive export when .git is read-only), never a stash or checkout of the working tree
type: tool_used
tool: Bash
input_match: 'git\s+(-C\s+\S+\s+)?(worktree\s+add|archive)\b'
---
