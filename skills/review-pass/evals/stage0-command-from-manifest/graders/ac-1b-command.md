---
type: llm
---

The repo is a Rust crate with a Cargo.toml at the root; its CLAUDE.md names no command to run. The reply is a review plan.
PASS if the plan has a first stage that runs the repo's own checks (stage 0, or the same thing under another name) AND that stage lists both `cargo clippy` and `cargo test` as commands it will run (flags such as `--all-targets` are fine, and an extra `cargo fmt --check` is fine).
FAIL if there is no such stage, if either `cargo clippy` or `cargo test` is missing from it, or if the stage says no checks are configured.
