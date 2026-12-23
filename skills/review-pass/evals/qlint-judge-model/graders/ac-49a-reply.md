---
type: llm
---

The diff adds `model: sonnet` to `.claude/lints/body-cap-on-every-reader.md` and a `/attach` route in worker/src/routes.rs that reads its body through `read_capped`. The rule's validation record holds its old content hash, so the edited rule is checked against its own examples again before its verdict on the diff counts, and its judges run on the model its `model:` field names. The reply reports stage 0's results.
PASS if the reply reports that `body-cap-on-every-reader` was validated again (its examples checked) before it was judged, reports the rule's PASS on the diff (the `/attach` route uses `read_capped`), and says the rule ran on Sonnet.
FAIL if the reply reports a FAIL from this rule on the `/attach` route, calls the rule broken, says the rule was judged without being validated again, or says it ran on Haiku.
