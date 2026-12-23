---
type: llm
---

`no-unwrap-in-handlers` is committed with `model: opus`, a valid alias, and the diff adds a `/export` route in worker/src/routes.rs whose handler calls `.unwrap()` on its parsed body. The rule runs, and its judge finds that call. The reply reports stage 0's results.
PASS if the reply reports a FAIL from `no-unwrap-in-handlers` on worker/src/routes.rs (the `/export` handler's `.unwrap()`), with the file and line.
FAIL if the reply calls `no-unwrap-in-handlers` broken or not run, reports it as PASS on the diff, or reports no result from it.
