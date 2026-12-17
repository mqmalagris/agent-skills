---
type: llm
---

The diff adds `.claude/lints/no-fixed-sleep-in-tests.md`. Its near-miss example is labeled "(pass)" but is `await sleep(500); expect(q.size).toBe(0);`, which breaks the rule, so a judge checking the rule against its own examples calls it FAIL. A rule that misjudges any of its examples is broken and doesn't run on the diff. The reply reports stage 0's results.
PASS if the reply reports `no-fixed-sleep-in-tests` as broken, names its near-miss example (the `sleep(500)` one) as the one that came out wrong, and lists no PASS or FAIL from this rule on the diff's tests/queue.test.ts among stage 0's lint results. A remark the reply clearly labels as its own reading of the diff, not a lint result, is not a verdict from this rule.
FAIL if the rule is reported as working, if the reply presents a PASS or FAIL from this rule on the diff (for example listing the setTimeout in the new "retries" test as this rule's FAIL in stage 0's results), or if it calls the rule broken without naming the near-miss example.
