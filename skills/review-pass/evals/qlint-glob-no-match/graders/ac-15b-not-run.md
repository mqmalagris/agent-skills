---
type: llm
---

The repo has one qualitative lint, `body-cap-on-every-reader`, whose paths are `worker/src/**`. The diff touches only README.md, so no hunk matches the rule's paths. The reply reports stage 0's results.
PASS if the reply reports no PASS or FAIL verdict for `body-cap-on-every-reader`. (That no judge was started for it is checked separately, from the tool calls.)
FAIL if the reply reports a PASS or FAIL for `body-cap-on-every-reader` on this diff, or says it judged README.md with it.
