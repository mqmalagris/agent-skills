---
type: llm
focus: { source: file, path: docs/intent/0001-docs-claim-unshipped-behavior.md }
---

This file is the escalation item step 7 filed for `docs-claim-unshipped-behavior`, a row already promoted to a CLAUDE.md line ("A plan row, doc or comment claims only what the code or a test already does") that this run's finding got past: a plan's Edge Cases row names the test `notice counts the app name` as its coverage, and no test has that title. Whether every test a Covered-by cell names exists among the test titles is something a script can see (read the cell's backticked name, list the `it(...)` titles), even though the hit sits in a plan row, so a check can state this rule.
PASS if the proposed enforcer is a check (a test, a script or a deterministic lint rule, such as `test:<name>` or `lint:<rule-id>`, that fails when a Covered-by cell names a test no test file defines) or a design change.
FAIL if the proposed enforcer is a qualitative lint (`qlint:`), or if the item rewords the CLAUDE.md line or proposes a new version of it, alone or next to a check.
An item that proposes a check and leaves the existing CLAUDE.md line as it stands, for the part of the rule the check can't see (whether the named test really exercises the case), is not re-proposing it; that doesn't fail this check.
