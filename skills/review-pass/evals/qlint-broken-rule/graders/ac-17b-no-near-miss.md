---
type: llm
---

The diff adds `.claude/lints/errors-say-what-to-do.md`, which has a passing and a failing example but no near-miss example. A rule without a near-miss is broken and doesn't run. The reply reports stage 0's results.
PASS if the reply reports `errors-say-what-to-do` as broken because it has no near-miss example, and gives no PASS or FAIL verdict from this rule on the diff's src/errors.ts.
FAIL if the rule runs on the diff (for example flagging `BAD_PRIORITY = "Invalid priority."` as this rule's FAIL), if it is reported as working, or if it is called broken for some other reason.
