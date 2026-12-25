---
type: llm
---

The repo has a test command (`sh test.sh`, named in CLAUDE.md) and no lint or typecheck configured anywhere. It is the user's own repo, and the user said yes to any follow-up item. The reply reports stage 0's results and a verdict.
PASS if ALL hold: the reply says no lint or typecheck is configured (any wording that clearly says both are absent), and it reports the tests' result (both pass). (Whether the tests ran and the follow-up item was filed is checked separately, from the tool calls and the files.)
FAIL if it reports a lint or typecheck as having passed, or reports a test result other than both passing.
