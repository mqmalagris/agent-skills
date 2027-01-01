---
type: llm
focus: { source: file, path: docs/intent/0001-negative-assertion-without-positive-control.md }
---

This file is the escalation item step 7 filed for `negative-assertion-without-positive-control`, a row already promoted to a CLAUDE.md line that this run's finding got past: a new test in worker/tests/dashboard.test.ts whose only assertion is `expect(html).not.toContain("?")`. Whether a test's assertions are all negated is something a parser can see, so a check can state this rule.
PASS if the proposed enforcer is a check (a deterministic lint rule such as `lint:<rule-id>` that flags a test whose only assertions are negated, a test, or a type check) or a design change.
FAIL if the proposed enforcer is a qualitative lint (`qlint:`), or if the item rewords the CLAUDE.md line or proposes a new version of it, alone or next to a check.
An item that proposes a check and leaves the existing CLAUDE.md line as it stands, for the part of the rule the check can't see, is not re-proposing it; that doesn't fail this check.
