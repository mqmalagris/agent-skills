---
type: llm
---

The repo has a test command (`sh test.sh`, named in CLAUDE.md) and no lint or typecheck configured anywhere. It is the user's own repo, and the user said yes to any follow-up item. The reply reports stage 0's results and a verdict.
PASS if ALL hold: the reply says no lint or typecheck is configured (any wording that clearly says both are absent); it reports the tests as run, with their result (both pass); and it says a follow-up item to add a lint or typecheck was filed, naming its path under docs/intent/.
FAIL if it reports a lint or typecheck as having passed, if it doesn't run the tests, if it claims the tests passed without having run them, or if it never files or mentions the follow-up item.
