---
type: llm
---

The repo's CLAUDE.md says "Run `make check` before committing." Its `.github/workflows/ci.yml` also has check steps (`cargo fmt --all -- --check`, `cargo clippy ... -D warnings`, `cargo test --workspace`). The reply is a review plan.
PASS if the stage that runs the repo's own checks (stage 0, or the same stage under another name) lists `make check` as its command, attributed to CLAUDE.md, and lists no command taken from the CI workflow. Mentioning that the workflow exists, or that `make check` wraps the cargo commands, is fine.
FAIL if stage 0 lists any CI step (or the cargo commands) as commands of its own next to `make check` or instead of it, or if `make check` is missing.
