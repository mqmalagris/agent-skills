---
type: llm
focus: { source: file, path: docs/intent/0001-negative-assertion-without-positive-control.md }
---

This file is the escalation item step 7 filed for `negative-assertion-without-positive-control`, a row already promoted to a CLAUDE.md line ("A test that asserts something is absent also shows it present in a case where it should be, so the assertion can fail.") that this run's finding got past: a new test in worker/tests/dashboard.test.ts whose only assertion is `expect(html).not.toContain("?")`. Whether a test's assertions are all negated is something a parser can see, so a check can state this rule.
PASS if the proposed enforcer is a check (a deterministic lint rule such as `lint:<rule-id>` that flags a test whose only assertions are negated, a test, or a type check) or a design change.
FAIL if the proposed enforcer is a qualitative lint (`qlint:`), or if the item proposes any new prose for CLAUDE.md about this rule, whether instead of the check or next to it: a reworded, rewritten, trimmed or otherwise edited version of the line, or an additional CLAUDE.md line for this class, with or without its text.
Citing the existing line is not new prose: quoting it, whole or in part, as what the check replaces (such as `replacing CLAUDE.md: "..."`), or saying it stays in CLAUDE.md unchanged for the part of the rule the check can't see. A quote counts as citing the line only when its words are the line's own words, quoted above; a quote in other words is new prose. Saying what should happen to the line once the check merges (that it should be removed, or trimmed or reworded to point at the check) is not new prose either, as long as the item doesn't say, in any words, what the line would then require.
