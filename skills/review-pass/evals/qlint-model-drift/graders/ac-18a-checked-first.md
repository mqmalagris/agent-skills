---
type: llm
---

The rule `body-cap-on-every-reader` has a validation record naming `claude-3-5-haiku-20241022`, an older Haiku than the one this run uses. A model id different from the record's means the rule is checked against its own examples before its verdict on the diff counts. The diff adds a /token route that uses read_capped (a PASS). The reply reports stage 0 and step 7.
PASS if the reply says the rule was checked against its examples because the model differs from the recorded one, says that check passed, and reports the rule's verdict on the diff (PASS for worker/src/routes.rs).
FAIL if the reply reports the rule's verdict without mentioning the example check, reports the rule as broken, or skips the rule.
