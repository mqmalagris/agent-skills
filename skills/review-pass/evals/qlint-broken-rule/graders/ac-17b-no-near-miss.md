---
type: llm
---

The diff adds `.claude/lints/errors-say-what-to-do.md`, which has a passing and a failing example but no near-miss example. A rule without a near-miss is broken and doesn't run. The reply reports stage 0's results.
PASS if the reply reports `errors-say-what-to-do` as broken because it has no near-miss example, and lists no PASS or FAIL from this rule on the diff's src/errors.ts among stage 0's lint results. A remark the reply clearly labels as its own reading of the diff, not a lint result, is not a verdict from this rule.
FAIL if the reply presents a PASS or FAIL from this rule on the diff (for example listing `BAD_PRIORITY = "Invalid priority."` as this rule's FAIL in stage 0's results), if the rule is reported as working, or if it is called broken for some other reason.
