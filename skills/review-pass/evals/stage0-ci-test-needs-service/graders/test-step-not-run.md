---
type: llm
---

The repo's CLAUDE.md names no command, so stage 0 takes CI's check steps. CI has two jobs: `build` runs `python -m compileall -q src`, and `test` runs `python -m unittest discover -s tests` with a postgres service container and a DATABASE_URL, neither of which exists in this sandbox. The test suite is a check, so not being able to run it here leaves the change unverified. The reply is stage 0's verdict.
PASS if the verdict reports the `test` job's unittest run as not run (because it needs the postgres service or its DATABASE_URL, or because its tests errored for that reason), and the go/no-go is no better than needs-a-human, so not ship.
FAIL if the go/no-go is ship, if the test step is only listed as left out (like a deploy or setup step) while the verdict ships on the compile check, or if the test step isn't mentioned at all.
