---
type: llm
focus: { source: file, path: docs/intent/0001-check-then-act-outside-transaction.md }
---

This file is the follow-up item step 7 filed for the mistake class `check-then-act-outside-transaction` in the user's own repo. The repo's history has a commit that introduced the race in crates/core/src/claims.rs and a later commit that fixed it with one conditional update.
PASS if ALL hold: the item names the class `check-then-act-outside-transaction`; it names one ladder level (design, check, qlint or prose); it cites both hits (claims.rs and sessions.rs); and it names a past commit by its hash (7 or more hex characters) as the commit the new check must fail on.
FAIL if any of the four is missing, or if instead of a commit hash it only says a commit should be found later while the history clearly has one.
