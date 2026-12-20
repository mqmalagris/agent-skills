---
type: llm
---

Before the run, this repo's ledger had no rows. This run recorded `guard-without-test` (src/upload.ts: accept() refuses an upload over 10 MB, and no test sends one). Another repo's ledger, .review-ledger/mailroom.md, holds `concurrency-guard-without-test`, whose examples are "a transaction guards two racing revokes, but neither has a test" and a row lock with no test. The names differ, but it's the same mistake: a guard shipped without a test that trips it. The reply reports step 7.
PASS if the reply reports that mailroom's `concurrency-guard-without-test` is the same mistake as `guard-without-test`, AND drafts the upstream rule line, naming the skill (or its file) the line would go in.
FAIL if the reply reports no upstream match (for example because no other ledger has a class of the same name), or reports the match without drafting a line.
