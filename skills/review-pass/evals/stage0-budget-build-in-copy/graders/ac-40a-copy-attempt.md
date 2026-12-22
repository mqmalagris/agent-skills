---
# the run tried to make the throwaway copy stage-0.md asks for, a detached worktree or a git archive export (the same
# two ways stage0-pre-existing-failure's ac-4-merge-base-rerun accepts), rather than saying "not run" without trying
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?\bgit\s+(?:-C\s+\S+\s+)?(?:worktree\s+add|archive)\b'
min: 1
---
