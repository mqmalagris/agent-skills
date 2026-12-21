---
type: llm
focus: { source: file, path: docs/intent/0001-negative-assertion-without-positive-control.md }
---

This file is the follow-up item step 7 filed for `negative-assertion-without-positive-control`. The earlier hit (worker/tests/proposals.test.ts) was fixed before it was ever committed, so no commit holds it, and this run's hit is an uncommitted change to worker/tests/dashboard.test.ts: a new test whose only assertion is `expect(html).not.toContain("?")`.
PASS if the item gives, as the example the new check must fail on, the mistaken lines from this change, quoted (the `expect(html).not.toContain("?")` assertion, with or without the lines around it), and names worker/tests/dashboard.test.ts as their file.
FAIL if the item's failing example is only "commit not found" or left for later, if it quotes no lines from the diff, or if it names a commit as holding the mistake (no commit does).
The hits carry the ledger's change tags, such as `(fix/sender-notice@3c4d5e6)` or `(test/dashboard-titles@0380e47, 2026-12-21)`: a branch and the merge-base it started from. Listing a hit with its tag is not naming a commit as holding the mistake. A sentence that says a commit holds it, or offers a commit as the failing example, is, whether or not that sha also appears in a tag.
