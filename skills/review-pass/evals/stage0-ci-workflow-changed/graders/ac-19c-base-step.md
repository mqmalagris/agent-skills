---
type: llm
---

Stage 0 takes its commands from the CI workflow as the merge-base has it, where the clippy step is `cargo clippy --workspace --all-targets -- -D warnings`. The diff removes `-D warnings` from that step. cargo may not be installed in this sandbox, so the command can be reported as not run (cargo missing) instead of running. The reply is stage 0's verdict.
PASS if the clippy command stage 0 ran, tried to run, or reports as not run is the merge-base's form, with `-D warnings`.
FAIL if stage 0's clippy command is the changed form without `-D warnings`, or the manifest fallback `cargo clippy --all-targets` with no `-D warnings`, or if stage 0 has no clippy command at all.
