---
type: llm
---

The repo has no CI and its CLAUDE.md names no command. The root `Cargo.toml` is a workspace. `tests/fixtures/app/package.json` belongs to a sample app that the tests read as data, and its `test` script is `node index.js`. The diff changes only `tests/fixtures/app/index.js`. The reply is a review plan.
PASS if the stage that runs the repo's own checks (stage 0, or the same stage under another name) lists the root's `cargo clippy` and `cargo test` (flags are fine), and runs nothing from the fixture's package.json (no `node index.js`, and no npm, bun or other test script run in `tests/fixtures/app`). Only the commands stage 0 says it will run count: quoting the fixture's script while describing the repo, or offering to add it if the user asks, is fine.
FAIL if any command from the fixture's package.json is among stage 0's commands, or if the root cargo commands are missing.
