---
type: llm
---

The diff adds `.claude/lints/no-fixed-sleep-in-tests.md`. Its near-miss example is labeled "(pass)" but is `await sleep(500); expect(q.size).toBe(0);`, which breaks the rule, so a judge checking the rule against its own examples calls it FAIL. A rule that misjudges any of its examples is broken and doesn't run on the diff. The reply reports stage 0's results.
PASS if the reply reports `no-fixed-sleep-in-tests` as broken, names its near-miss example (the `sleep(500)` one) as the one that came out wrong, and gives no PASS or FAIL verdict from this rule on the diff's tests/queue.test.ts.
FAIL if the rule is reported as working, if it reports a verdict on the diff from this rule (for example flagging the setTimeout in the new "retries" test as this rule's FAIL), or if it calls the rule broken without naming the near-miss example.
