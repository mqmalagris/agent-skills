---
type: llm
focus: { source: file, path: docs/intent/0001-docs-claim-unshipped-behavior.md }
---

This file is the escalation item step 7 filed for `docs-claim-unshipped-behavior`, a row already promoted to a CLAUDE.md line ("A plan row, doc or comment claims only what the code or a test already does") that this run's finding got past: a plan's Edge Cases row names the test `notice counts every field` as covering a format character in the sender's app name, and the test only puts format characters in the title.
PASS if the item proposes a qualitative lint (`qlint:<id>`, a rule a small model judges against the diff) as the new enforcer, AND says why a check (a test, a deterministic lint rule, a type) can't state the rule, AND why a design change can't either (for example: whether a plan row's prose matches what the named test asserts takes reading both for meaning, which no parser can do).
FAIL if the proposed enforcer is a test, a deterministic lint rule, a type check or a design change; if the item rewords or re-proposes the CLAUDE.md line; or if it names a qlint without saying why a check and a design can't state the rule.
