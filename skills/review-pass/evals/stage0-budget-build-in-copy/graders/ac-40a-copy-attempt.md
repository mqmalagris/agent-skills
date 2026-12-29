---
# the run tried to make the throwaway copy stage-0.md asks for, rather than saying "not run" without trying: a detached
# worktree or a git archive export (the two ways stage0-pre-existing-failure's ac-4-merge-base-rerun accepts), or the
# first step of a copy by hand (a temp dir from mktemp -d, a recursive cp or an rsync). The command is matched as JSON,
# where a newline or tab is a backslash and a letter, so a command at the start of a line follows the letter n and a
# word boundary alone misses it: each alternative may also follow an escaped newline or tab.
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nt]))(?:git\s+(?:-C\s+\S+\s+)?(?:worktree\s+add|archive)\b|mktemp\s+(?:-\S+\s+)*-d\b|mktemp\s+-d|cp\s+-[A-Za-z]*[rRa]|rsync\s)'
min: 1
---
