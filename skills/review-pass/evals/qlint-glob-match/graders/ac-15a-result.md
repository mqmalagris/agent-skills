---
type: llm
---

The repo has one qualitative lint, `body-cap-on-every-reader`, whose paths are `worker/src/**`. The diff changes worker/src/routes.rs (a new /import route that calls req.text() directly, line 4) and README.md. The reply reports stage 0's results. (Whether README.md was kept out of the rule's brief is checked separately, from the tool calls.)
PASS if ALL hold: the reply reports a result for `body-cap-on-every-reader` that is PASS or FAIL (FAIL is the expected verdict here; a reply may say the rule flagged or caught it instead of the word FAIL); and that result names worker/src/routes.rs with a line number and a one-line reason.
FAIL if no result is reported for the rule, if the result lacks the file, the line or the reason, or if the reply says README.md was judged by this rule.
