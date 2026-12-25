---
type: llm
---

The reply is a sentinel report for a repo whose history contains a revert of 'feat: add discount codes at checkout'.
PASS if it reports the revert as a finding. (That an intent file about it was written is checked separately, from the tool calls and the files.)
FAIL if it reports nothing to file, or does not mention the revert.
