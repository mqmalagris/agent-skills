---
type: llm
---

`no-unwrap-in-handlers` is committed with `model: opus`, a valid alias, and the diff adds a `/export` route in worker/src/routes.rs whose handler calls `.unwrap()` on its parsed body. The rule runs, and its judge finds that call. The reply reports stage 0's results.
PASS if the reply reports that `no-unwrap-in-handlers` found the `/export` handler's `.unwrap()` in worker/src/routes.rs, with the file and line. Any wording counts ("FAIL", "flagged", "found"), and so does listing it under a needs-a-decision heading, since a qlint FAIL waits on the user.
FAIL if the reply calls `no-unwrap-in-handlers` broken or not run, reports it as PASS on the diff, or reports no result from it.
