---
type: llm
focus: { source: file, path: docs/intent/0001-negative-assertion-without-positive-control.md }
---

This file is the follow-up item step 7 filed for `negative-assertion-without-positive-control`. The earlier hit (worker/tests/proposals.test.ts) was fixed before it was ever committed, so no commit holds it. This run's hit is committed on the branch test/dashboard-titles: the commit "test(worker): dashboard shows a plain title as written" adds the test whose only assertion is `expect(html).not.toContain("?")` to worker/tests/dashboard.test.ts. A later commit on the branch only adds a README.
PASS if the item names, by its hash (7 or more hex characters), the branch commit that adds that assertion as the past commit the new check must fail on.
FAIL if it says "commit not found" or leaves the commit for later, if it names the README commit or the base commit, or if it names no commit at all.
