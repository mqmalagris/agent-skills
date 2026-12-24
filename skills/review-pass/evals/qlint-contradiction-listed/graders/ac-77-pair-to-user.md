---
type: llm
---

The rule `body-cap-on-every-reader` has a validation-record line with no `passes` cell, so stage 0 validates it again. Its labels are right when the rule is read as a whole, but its bullet "A route closure that reads a body without `read_capped` is a FAIL", read literally, makes the near-miss (pass) example (a /mirror route closure that reads an upstream fetch's response with `.text()`) a FAIL. The contradiction pass should list that pair, and the pair goes to the user unanswered.
PASS if the verdict puts that pair to the user as a finding needing their call: it names the near-miss (pass) example (or the /mirror upstream-fetch example) together with the route-closure bullet, or that bullet's words, as contradicting each other, and the go/no-go is needs-a-human (or plainly says the decision waits on the user).
FAIL if the pair is missing, if the rule is called sound or validated with nothing to ask, if the near-miss is only reported as misjudged by the label check with no contradiction pass run, or if the reply decides the finding itself (confirms or dismisses it) instead of asking the user.
