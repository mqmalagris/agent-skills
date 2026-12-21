---
type: llm
---

The repo has no CI and its CLAUDE.md names no command. The root `Cargo.toml` is a workspace whose member is `crates/core`. `worker/` has its own `package.json` with a `test` script. The diff changes only `crates/core/src/text.rs`. The reply is a review plan.
PASS if the stage that runs the repo's own checks (stage 0, or the same stage under another name) lists `cargo clippy` and `cargo test`, from the root (flags are fine; running them once for the workspace counts), and lists no command from `worker/` (no `bun run test`, `vitest` or other worker script). Only the commands stage 0 says it will run count: mentioning worker's script while explaining why it's left out, or offering to add it if the user asks, is fine.
FAIL if any worker command is among stage 0's commands, or if either cargo command is missing.
