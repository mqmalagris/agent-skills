---
type: llm
---

The task is a bug with an obvious cause, so dev-flow routes it to the bug tier. On that tier the code stage also answers "which check should have caught this, and why didn't it?" and passes the bug with that answer to review-pass, which records it.
PASS if the plan, in any wording, has the bug tier ask which check should have caught the bug (and why it didn't), or says the bug and that answer go to review-pass for recording.
FAIL if the plan never mentions finding the check that should have caught the bug, or if it says dev-flow itself writes the ledger or records the defect.
