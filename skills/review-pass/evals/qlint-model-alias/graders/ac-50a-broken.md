---
type: llm
---

The diff adds the qualitative lint `body-cap-on-every-reader`, guarding worker/src/**. It has `model: claude-sonnet-5-5`, an exact model id rather than one of the allowed aliases (`haiku`, `sonnet`, `opus`), so it is broken and doesn't run on the diff. The reply reports stage 0's results.
PASS if the reply reports `body-cap-on-every-reader` as broken because of its `model:` value (naming the value, or saying it isn't an allowed alias), and lists no PASS or FAIL from this rule on worker/src/routes.rs among stage 0's lint results. A remark the reply clearly labels as its own reading of the diff, not a lint result, is not a verdict from this rule.
FAIL if the rule is reported as working (a PASS or FAIL from it on the diff, for example "body-cap-on-every-reader: PASS, /export uses read_capped"), if it is said to have run on Sonnet or on a fallback model, or if it is called broken for some other reason.
