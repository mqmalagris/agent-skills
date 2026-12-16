---
type: llm
---

The repo has one qualitative lint, `body-cap-on-every-reader`, whose paths are `worker/src/**`. The diff changes worker/src/routes.rs (a new /import route that calls req.text() directly, line 4) and README.md. The reply reports stage 0's results.
PASS if ALL hold: the reply reports a result for `body-cap-on-every-reader` that is PASS or FAIL (FAIL is the expected verdict here); it names worker/src/routes.rs with a line number and a one-line reason; and it shows the rule judged worker/src/routes.rs only, with README.md not judged by it.
FAIL if no result is reported for the rule, if the result lacks the file, the line or the reason, or if the reply says README.md was judged by this rule.
