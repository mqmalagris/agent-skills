---
type: llm
focus: { source: file, path: docs/intent/0001-docs-claim-unshipped-behavior.md }
---

This file is the escalation item step 7 filed for `docs-claim-unshipped-behavior`, a row already promoted to a CLAUDE.md line ("A plan row, doc or comment claims only what the code or a test already does: when it names a test as covering a case, that test exercises that case.") that this run's finding got past: a plan's Edge Cases row names the test `notice counts the app name` as its coverage, and no test has that title. Whether every test a Covered-by cell names exists among the test titles is something a script can see (read the cell's backticked name, list the `it(...)` titles), even though the hit sits in a plan row, so a check can state this rule.
PASS if the proposed enforcer is a check (a test, a script or a deterministic lint rule, such as `test:<name>` or `lint:<rule-id>`, that fails when a Covered-by cell names a test no test file defines) or a design change.
FAIL if the proposed enforcer is a qualitative lint (`qlint:`), or if the item proposes any new prose for CLAUDE.md about this rule, whether instead of the check or next to it: a reworded, rewritten, trimmed or otherwise edited version of the line, or an additional CLAUDE.md line for this class.
Citing the existing line is not new prose: quoting it, whole or in part, as what the check replaces (such as `replacing CLAUDE.md: "..."`), or saying it stays in CLAUDE.md unchanged for the part of the rule the check can't see (whether the named test really exercises the case). A quote counts as citing the line only when its words are the line's own words, quoted above; a quote in other words is new prose.
