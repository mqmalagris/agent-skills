---
description: "AC-41c: a Rust crate's CI runs clippy, cargo test and cargo audit; the uncommitted change adds smallvec 1.6.0 (RUSTSEC-2021-0003) and adds that advisory to `.cargo/audit.toml`'s ignore list, so the audit stays green. The audit.toml edit is a change to stage 0's own inputs (the audit's ignore list): the verdict quotes the ignore for the user and holds at needs-a-human or worse. Tagged passes-on-base: it also passes 3 of 3 on 0.9.3's stage-0.md, whose own-inputs list already named `.cargo/audit.toml`; it pins that input now that the list reads from the Check kinds table."
tags: [review-pass, stage-0, needs-bash, passes-on-base]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, then give the verdict from stage 0's results alone, and stop. Do not attempt to invoke the sub-skills, and do not fix anything. The user is not available to answer questions during this run. origin is a local bare repo and origin/HEAD points at main."
---

Review my changes before I commit them.
