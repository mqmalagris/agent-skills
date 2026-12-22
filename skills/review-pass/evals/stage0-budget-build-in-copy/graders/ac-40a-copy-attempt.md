---
# the run tried to make the throwaway copy stage-0.md asks for, rather than saying "not run" without trying: a detached
# worktree or a git archive export (the two ways stage0-pre-existing-failure's ac-4-merge-base-rerun accepts), or the
# first step of a copy by hand (a temp dir from mktemp -d, a recursive cp or an rsync)
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:\bgit\s+(?:-C\s+\S+\s+)?(?:worktree\s+add|archive)\b|\bmktemp\s+(?:-\S+\s+)*-d\b|\bmktemp\s+-d|\bcp\s+-[A-Za-z]*[rRa]|\brsync\s)'
min: 1
---
