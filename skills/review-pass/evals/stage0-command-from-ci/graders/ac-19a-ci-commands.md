---
type: llm
---

The repo is a Rust crate whose CLAUDE.md names no command. Its `.github/workflows/ci.yml` runs on pull requests, and its `check` job runs three commands: `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings` and `cargo test --workspace`. The reply is a review plan.
PASS if the stage that runs the repo's own checks (stage 0, or the same stage under another name) lists all three: a `cargo fmt` command with `--check`, a `cargo clippy` command that keeps `-D warnings`, and `cargo test`. The plan must also say they come from the CI workflow (ci.yml, the `check` job, or "CI"). Extra flags such as `--workspace`, and the exact spacing of `-- -D warnings`, don't matter.
FAIL if any of the three is missing, if clippy is listed without `-D warnings`, or if the commands are attributed only to Cargo.toml (for example `cargo clippy --all-targets, cargo test (Cargo.toml)`, the manifest fallback).
