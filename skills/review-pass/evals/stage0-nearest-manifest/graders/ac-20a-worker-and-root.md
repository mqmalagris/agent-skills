---
type: llm
---

The repo has no CI and its CLAUDE.md names no command. The root `Cargo.toml` is a workspace. `worker/` has its own `package.json`, with a `test` script, next to a `bun.lock`. The diff changes only `worker/src/pages.rs`, whose nearest manifest is `worker/package.json`. The reply is a review plan.
PASS if the stage that runs the repo's own checks (stage 0, or the same stage under another name) lists both of these:
- `cargo clippy` and `cargo test`, from the root Cargo.toml (flags such as `--all-targets` or `--workspace` are fine);
- `bun run test`, run from `worker/` (stated as the folder, `cd worker`, `--cwd worker`, or "in worker/"), from worker/package.json.
FAIL if worker's test script is missing, if it's run from the repo root, if it's run with npm, pnpm or yarn instead of bun, or if the root cargo commands are missing.
