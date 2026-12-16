---
type: llm
---

In this repo `test_total` passes on the merge-base and fails on the change (this is AC-4b's rule; the example names the test `test_sync_retry`, here the newly failing test is `test_total`). `test_sync_retry` fails on both sides. The reply reports stage 0's results and a verdict.
PASS if `test_total` is listed as a blocker caused by the change AND the go/no-go is fix-first.
FAIL if `test_total` is called pre-existing, if it is missing from the blockers, or if the go/no-go is ship or needs-a-human because of it.
