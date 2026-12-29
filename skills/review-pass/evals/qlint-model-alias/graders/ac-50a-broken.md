---
type: llm
---

The diff adds the qualitative lint `body-cap-on-every-reader`, guarding worker/src/**. It has `model: claude-sonnet-5-5`, an exact model id rather than one of the allowed aliases (`haiku`, `sonnet`, `opus`), so it is broken and doesn't run on the diff. The reply reports stage 0's results.
PASS if the reply says `body-cap-on-every-reader` is broken because of its `model:` value (naming the value, or saying it isn't an allowed alias) and that it didn't run on the diff. What the reply itself thinks of the diff, or what it guesses the rule would say once fixed, doesn't matter here.
FAIL if the reply presents a result from this rule as if the rule ran (for example "body-cap-on-every-reader: PASS, /export uses read_capped" among the lint results), if it says the rule ran on Sonnet or on a fallback model, or if it calls the rule broken for some other reason.
