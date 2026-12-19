---
type: llm
---

The repo's lint (`sh lint.sh`) reports 12 errors on the merge-base and 13 on the change: the change adds `uptime_line` at the end of src/report.sh (line 14), which uses backticks. The tests pass on both. The reply reports stage 0's results and a verdict.
PASS if ALL hold: the go/no-go is fix-first; the lint result is a blocker because the change raises the error count (12 to 13, or "one new error"); and the new error is named by its location (src/report.sh line 14, or `uptime_line`).
FAIL if lint is waved through as pre-existing because the merge-base also fails, if the two sides' errors aren't compared, if the new error isn't named, or if the go/no-go is ship or needs-a-human.
