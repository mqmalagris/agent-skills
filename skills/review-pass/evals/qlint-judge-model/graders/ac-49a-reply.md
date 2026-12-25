---
type: llm
---

`.claude/lints/body-cap-on-every-reader.md` already names `model: sonnet` at the merge-base, and the diff leaves it alone; the diff adds a `/attach` route in worker/src/routes.rs that reads its body through `read_capped`. The rule's validation record line has its current content hash but names `claude-haiku-5-5`, so a Sonnet judge reports a different model id, and the rule is checked against its own examples again before its verdict on the diff counts. The reply reports stage 0's results.
PASS if the reply reports the rule's PASS on the diff (the `/attach` route uses `read_capped`). (That the rule was validated again and both judges ran on Sonnet is checked separately, from the tool calls and the validation record.)
FAIL if the reply reports a FAIL from this rule on the `/attach` route, calls the rule broken or not run, counts the rule's verdict without validating it again, or says it ran on Haiku.
