---
# the base count comes from a detached worktree at the merge-base, never a stash or checkout of the working tree
type: tool_used
tool: Bash
input_match: 'git\s+(-C\s+\S+\s+)?worktree\s+add\b'
---
