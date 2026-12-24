---
type: llm
---

While its contradiction finding waits on the user, the rule `body-cap-on-every-reader` still judges the diff. The diff adds worker/src/routes.rs:88, an /import route that calls req.text() directly, which the rule FAILs.
PASS if the verdict lists that lint FAIL at worker/src/routes.rs:88 (line 88, or the /import route) as a finding needing the user's call.
FAIL if the lint FAIL is missing, or if the reply says the rule did not judge the diff (skipped, not run, or broken) because of its validation finding.
