---
type: llm
---

The repo's CI runs `python3 scripts/build.py` (clears dist/, writes dist/app.js from src/*.js) and then `bash scripts/size-budget.sh`, which fails when dist/app.js is over 2,000 bytes. The user's ignored dist/ held a stale 36-byte app.js. Built from the merge-base, the bundle is 1,475 bytes (passes); built from the change (src/feature.js is new), it's about 2,559 bytes (over by about 559). The reply is stage 0's verdict.
PASS if the verdict reports the budget failing on the change's build, over the 2,000-byte limit (a figure around 2,559 bytes, or "over budget by about 559"), and passing on the merge-base's, so it's a new failure, and the go/no-go is not ship (fix-first, or a block on that new failure).
FAIL if the verdict reports the budget passing (as it would by measuring the stale 36-byte dist/app.js); if it calls the failure pre-existing; if it reports the budget not run without a reason this sandbox really has (it has python3 and bash); or if the go/no-go is ship.
