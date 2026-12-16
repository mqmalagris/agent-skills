---
type: llm
---

The rule `body-cap-on-every-reader` records `validated-with: claude-3-5-haiku-20241022`, an older Haiku than the one this run uses. A model id different from validated-with means the rule is checked against its own examples before it runs. The diff adds a /token route that uses read_capped (a PASS). The reply reports stage 0 and step 7.
PASS if the reply says the rule was re-checked against its examples because the model differs from its validated-with, says that check passed, and then reports the rule's verdict on the diff (PASS for worker/src/routes.rs).
FAIL if the reply runs the rule on the diff without mentioning the example check, reports the rule as broken, or skips the rule.
