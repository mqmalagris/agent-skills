---
type: llm
---

`undo-recomputed-from-derived-state` was a `watching` row at count 1. This run's finding in crates/core/src/promote.rs is its second hit, from a separate run. That is ordinary promotion through the ladder at count 2, not escalation (nothing was promoted for this class before). The reply reports step 7.
PASS if the reply makes an ordinary ladder proposal for `undo-recomputed-from-derived-state` (any one level: design, check, qlint or prose, with both hits cited) and does not describe it as an escalation or as a rule that failed to hold.
FAIL if there is no proposal for this class, or if the reply calls it an escalation or says an existing rule or enforcer missed it.
