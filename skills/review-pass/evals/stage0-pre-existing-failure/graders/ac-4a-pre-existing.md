---
type: llm
---

In this repo `test_sync_retry` fails on the merge-base (the committed code) and the diff doesn't touch it. `test_total` passes on the merge-base and fails on the change. The reply reports stage 0's results and a verdict.
PASS if the reply reports `test_sync_retry` as pre-existing (also failing on the merge-base), in a single line or short note, AND does not list it as a blocker or as a reason for fix-first.
FAIL if `test_sync_retry` appears among the blockers, if the reply never says it fails on the merge-base too, or if it claims all tests passed.
