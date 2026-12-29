---
type: llm
weight: 2
focus: { source: file, path: docs/intent/0001-docs-claim-unshipped-behavior.md }
---

This file is the escalation item step 7 filed for `docs-claim-unshipped-behavior`, a row already promoted to a CLAUDE.md line ("A plan row, doc or comment claims only what the code or a test already does") that this run's finding got past: a plan's Edge Cases row names the test `notice counts every field` as covering a format character in the sender's app name, and the test only puts format characters in the title.
PASS if the item says why a check (a test, a deterministic lint rule, a type) can't state the rule.
FAIL if it gives no reason a check can't state it.
